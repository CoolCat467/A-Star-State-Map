"""State Map Web Server - Simple website to create and view state_maps.

Copyright (C) 2026  CoolCat467

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.
"""

from __future__ import annotations

__title__ = "State Map Webserver"
__author__ = "CoolCat467, Oscar Hanson, and UltraProcessor"
__version__ = "0.0.0"
__license__ = "GNU General Public License Version 3"


import argparse
import sys
import traceback
from collections.abc import (
    AsyncIterator,
    Iterable,
)
from os import makedirs, path
from pathlib import Path
from typing import TYPE_CHECKING, Final, TypedDict

import platformdirs
import trio
from hypercorn.config import Config
from hypercorn.trio import serve
from quart import request
from quart.templating import stream_template
from quart_trio import QuartTrio

from state_map.elapsed import combine_end, get_elapsed
from state_map.graph import (
    Edge,
    Graph,
    Node,
)
from state_map.server_utils import (
    find_ip,
    get_exception_page,
    pretty_exception,
)

if sys.version_info < (3, 11):
    import tomli as tomllib
    from exceptiongroup import BaseExceptionGroup
else:
    import tomllib

if TYPE_CHECKING:
    from typing_extensions import ParamSpec
    from werkzeug import Response as WerkzeugResponse

    PS = ParamSpec("PS")

FILE_TITLE: Final = __title__.lower().replace(" ", "-").replace("-", "_")
CONFIG_PATH: Final = trio.Path(
    platformdirs.user_config_path(FILE_TITLE, __author__),
)
DATA_PATH: Final = trio.Path(
    platformdirs.user_data_path(FILE_TITLE, __author__),
)
MAIN_CONFIG: Final = CONFIG_PATH / "config.toml"


class AppData(TypedDict):
    """Global shared application data."""

    states: dict[str, list[tuple[int, str]]]
    city_lookup: dict[int, str]
    graph: Graph


app: Final = QuartTrio(  # pylint: disable=invalid-name
    __name__,
    static_folder="static",
    template_folder="templates",
)
PARENT_DIR = Path(__file__).resolve().parent
CITY_DATA_CSV = PARENT_DIR / "cities.csv"
ROAD_DATA_CSV = PARENT_DIR / "edges.csv"
graph = Graph.read_from_csv(CITY_DATA_CSV, ROAD_DATA_CSV)
APP_DATA = AppData(
    states=graph.get_state_map(),
    city_lookup=graph.get_city_id_map(),
    graph=graph,
)
del graph


@app.get("/")
async def root_get() -> AsyncIterator[str]:
    """Handle main page GET request."""
    return await stream_template(
        "root_get.html.jinja",
        states=APP_DATA["states"],
    )


def format_result_path(
    result_path: list[tuple[Node, Edge]],
) -> tuple[list[str], float, int]:
    """Return a formatted result path from pathfinding results."""
    total_distance = 0.0
    total_duration_minutes = 0

    path = []

    if result_path:
        node, last_edge = result_path[0]
        path.append(
            f"Start position: {node.name}, {node.state}",
        )

    for node, edge in result_path[1:]:
        total_distance += last_edge.distance_in_miles
        total_duration_minutes += last_edge.time_in_minutes

        path.append(
            f"Take {last_edge.name} to {node.name}, {node.state}",
        )

        last_edge = edge
    path.append("Arrival at destination.")
    return path, total_distance, total_duration_minutes


@app.post("/")
@pretty_exception
async def root_post() -> (
    WerkzeugResponse | AsyncIterator[str] | tuple[AsyncIterator[str], int]
):
    """Handle page POST."""
    multi_dict = await request.form
    data = multi_dict.to_dict()

    # create state_map
    start_city_id = data.get("start_city_id")
    end_city_id = data.get("end_city_id")
    shortest_distance = "shortest_time" not in data

    city_lookup = APP_DATA["city_lookup"]

    errors = []

    if not start_city_id:
        errors.append("Missing <code>start_city_id</code> field.")
    if not isinstance(start_city_id, str):
        errors.append(
            "<code>start_city_id</code> field type must be a string.",
        )
    elif not start_city_id.isdecimal():
        errors.append(
            "<code>start_city_id</code> field value must be a decimal.",
        )
    elif int(start_city_id) not in city_lookup:
        errors.append(
            "<code>start_city_id</code> field value invalid.",
        )

    if not end_city_id:
        errors.append("Missing <code>end_city_id</code> field.")
    if not isinstance(end_city_id, str):
        errors.append("<code>end_city_id</code> field type must be a string.")
    elif not end_city_id.isdecimal():
        errors.append(
            "<code>end_city_id</code> field value must be a decimal.",
        )
    elif int(end_city_id) not in city_lookup:
        errors.append(
            "<code>end_city_id</code> field value invalid.",
        )

    if errors:
        return await get_exception_page(
            400,  # bad request
            "Bad Request",
            "\n<br>\n".join(errors),
            request.url,
        )

    assert isinstance(start_city_id, str)
    assert isinstance(end_city_id, str)

    numeric_start_city_id = int(start_city_id)
    numeric_end_city_id = int(end_city_id)

    graph = APP_DATA["graph"]

    start_city = city_lookup[numeric_start_city_id]
    end_city = city_lookup[numeric_end_city_id]

    def distance_function(edge: Edge) -> float:
        return edge.distance_in_miles

    def time_function(edge: Edge) -> int:
        return edge.time_in_minutes

    result = await trio.to_thread.run_sync(
        graph.a_star,
        start_city,
        end_city,
        distance_function if shortest_distance else time_function,
    )

    if result is None:
        path = [f"No known path exists from {start_city} to {end_city}"]
    else:
        path, miles, minutes = format_result_path(result)

        type_display = (
            "Shortest Distance" if shortest_distance else "Shortest Time"
        )
        path.insert(0, f"Path for {type_display}")

        path.append(f"Total distance: {miles:.1f} miles")
        elapsed_time = get_elapsed(minutes * 60) or "0 seconds"
        path.append(f"Total travel time: {elapsed_time}")

    return await stream_template(
        "root_post.html.jinja",
        states=APP_DATA["states"],
        start_city_id=numeric_start_city_id,
        end_city_id=numeric_end_city_id,
        path=path,
    )


def run_server(
    secure_bind_port: int | None = None,
    insecure_bind_port: int | None = None,
    ip_addr: str | None = None,
    hypercorn: dict[str, object] | None = None,
) -> None:
    """Asynchronous Entry Point."""
    if secure_bind_port is None and insecure_bind_port is None:
        raise ValueError(
            "Port must be specified with `port` and or `ssl_port`!",
        )

    if not ip_addr:
        ip_addr = find_ip()

    if not hypercorn:
        hypercorn = {}

    ##    logs_path = DATA_PATH / "logs"
    ##    if not path.exists(logs_path):
    ##        makedirs(logs_path)

    ##    print(f"Logs Path: {str(logs_path)!r}\n")

    try:
        # Hypercorn config setup
        config: dict[str, object] = {
            "accesslog": "-",
            ##"errorlog": logs_path / time.strftime("log_%Y_%m_%d.log"),
        }
        # Load things from user controlled toml file for hypercorn
        config.update(hypercorn)
        # Override a few particularly important details if set by user
        config.update(
            {
                "worker_class": "trio",
            },
        )
        # Make sure address is in bind

        if insecure_bind_port is not None:
            raw_bound = config.get("insecure_bind", [])
            if not isinstance(raw_bound, Iterable):
                raise ValueError(
                    "main.bind must be an iterable object (set in config file)!",
                )
            bound = set(raw_bound)
            bound |= {f"{ip_addr}:{insecure_bind_port}"}
            config["insecure_bind"] = bound

            # If no secure port, use bind instead
            if secure_bind_port is None:
                config["bind"] = config["insecure_bind"]
                config["insecure_bind"] = []

            insecure_locations = combine_end(
                f"http://{addr}" for addr in sorted(bound)
            )
            print(f"Serving on {insecure_locations} insecurely")

        if secure_bind_port is not None:
            raw_bound = config.get("bind", [])
            if not isinstance(raw_bound, Iterable):
                raise ValueError(
                    "main.bind must be an iterable object (set in config file)!",
                )
            bound = set(raw_bound)
            bound |= {f"{ip_addr}:{secure_bind_port}"}
            config["bind"] = bound

            secure_locations = combine_end(
                f"https://{addr}" for addr in sorted(bound)
            )
            print(f"Serving on {secure_locations} securely")

        app.config["EXPLAIN_TEMPLATE_LOADING"] = False

        # We want pretty html, no jank
        app.jinja_options = {
            "trim_blocks": True,
            "lstrip_blocks": True,
        }

        app.add_url_rule("/<path:filename>", "static", app.send_static_file)

        config_obj = Config.from_mapping(config)

        print("(CTRL + C to quit)")

        trio.run(serve, app, config_obj)
    except BaseExceptionGroup as exc:
        caught = False
        for ex in exc.exceptions:
            if isinstance(ex, KeyboardInterrupt):
                print("Shutting down from keyboard interrupt")
                caught = True
                break
        if not caught:
            traceback.print_exception(exc)
            raise


DEFAULT_CONFIG_TOML: Final = """[main]
# Port server should run on.
# You might want to consider changing this to 80
port = 3004

# Port for SSL secured server to run on
#ssl_port = 443

# Helpful stack exchange website question on how to allow non root processes
# to bind to lower numbered ports
# https://superuser.com/questions/710253/allow-non-root-process-to-bind-to-port-80-and-443
# Answer I used: https://superuser.com/a/1482188/1879931

[hypercorn]
# See https://hypercorn.readthedocs.io/en/latest/how_to_guides/configuring.html#configuration-options
use_reloader = false
# SSL configuration details
#certfile = "/home/<your_username>/letsencrypt/config/live/<your_domain_name>.duckdns.org/fullchain.pem"
#keyfile = "/home/<your_username>/letsencrypt/config/live/<your_domain_name>.duckdns.org/privkey.pem"
"""


def run() -> None:
    """Run scanner server."""
    parser = argparse.ArgumentParser(
        description="Simple website to create and view state maps. ",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"{__title__} v{__version__}",
        help="Show the program version and exit.",
    )
    parser.add_argument(
        "--create-default-config",
        action="store_true",
        help="Create or overwrite the default configuration file.",
    )
    parser.add_argument(
        "--local",
        action="store_true",
        help="Bind to localhost (127.0.0.1) instead of public ip address.",
    )

    args = parser.parse_args()

    if args.create_default_config:
        print(
            f"Creating/overwriting configuration file located at {str(MAIN_CONFIG)!r} with default...",
        )
        if not path.exists(CONFIG_PATH):
            makedirs(CONFIG_PATH)

        with open(MAIN_CONFIG, "w", encoding="utf-8") as fp:
            fp.write(DEFAULT_CONFIG_TOML)

        print("Action complete.")
        return

    if path.exists(MAIN_CONFIG):
        print(f"Reading configuration file {str(MAIN_CONFIG)!r}...\n")

        with open(MAIN_CONFIG, "rb") as fp:
            config = tomllib.load(fp)
    else:
        print(
            f"Configuration file {str(MAIN_CONFIG)!r} not found, loading default.",
        )
        config = tomllib.loads(DEFAULT_CONFIG_TOML)

    main_section = config.get("main", {})

    insecure_bind_port = main_section.get("port", None)
    secure_bind_port = main_section.get("ssl_port", None)

    hypercorn: dict[str, object] = config.get("hypercorn", {})

    ip_address: str | None = None
    if args.local:
        ip_address = "127.0.0.1"

    run_server(
        secure_bind_port=secure_bind_port,
        insecure_bind_port=insecure_bind_port,
        ip_addr=ip_address,
        hypercorn=hypercorn,
    )


if __name__ == "__main__":
    run()
