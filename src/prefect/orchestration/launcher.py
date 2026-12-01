"""QualiCharge prefect : orchestration.

Launcher: launch a set of indicators.
"""

import json
from datetime import datetime, timedelta, timezone

import pandas as pd
from prefect import flow, runtime
from prefect.artifacts import create_markdown_artifact
from prefect.deployments import run_deployment
from slugify import slugify

FLOW = "flow"
PARAMETERS = "parameters"


@flow(flow_run_name="launch-{name}")
def launch(
    name: str, deployments: str, minutes: int = 0, create_artifact: bool = True
) -> pd.DataFrame:
    """Launch a list of flows.

    deployments : json string of list of dict
           "flow" (str) : flow/deployment
           "parameters" (dict) : parameters of the flow (optional)
    """
    log = pd.DataFrame(columns=["deploiement", "resultat", "début", "fin", "erreur"])
    list_of_deployments = json.loads(deployments)
    errors: list[str] = []

    for idx, deployment in enumerate(list_of_deployments):
        deployment_name = deployment.get(FLOW)
        start: datetime | None = None
        end: datetime | None = None
        error: str | None = None
        completed = False

        try:
            if not deployment_name:
                raise ValueError("Missing deployment name")

            result = run_deployment(
                name=deployment_name,
                parameters=deployment.get(PARAMETERS, {}),
                scheduled_time=datetime.now(timezone.utc) + timedelta(minutes=minutes),
            )  # type: ignore
            start = result.start_time  # type: ignore
            end = result.end_time  # type: ignore

            if result.state is None:  # type: ignore
                raise RuntimeError("Missing state")

            completed = result.state.is_completed()  # type: ignore

        except Exception as exc:
            error = f"Failure: {idx}, {deployment_name}: {exc}"
            errors.append(error)

        log.loc[len(log)] = [
            deployment_name,
            completed,
            start,
            end,
            error,
        ]

    if create_artifact:
        create_markdown_artifact(
            key=slugify(runtime.flow_run.name),
            markdown=log.to_markdown(),
            description=f"launcher report : {name}",
        )

    if errors:
        raise RuntimeError("\n".join(errors))

    return log
