from pathlib import Path
import runpy
from types import SimpleNamespace


ROOT = Path(__file__).resolve().parents[1]
try:
    runpy.run_path(str(ROOT / "tests" / "validate_tool_runtime.py"))
except SystemExit as exc:
    if exc.code != 0:
        raise

from QGISMCP.qgis_mcp.tools import processing


class Provider:
    def __init__(self, provider_id, algorithms):
        self._id = provider_id
        self._algorithms = algorithms

    def id(self):
        return self._id

    def name(self):
        return self._id

    def algorithms(self):
        return self._algorithms


class Algorithm:
    def __init__(self, algorithm_id, provider):
        self._id = algorithm_id
        self._provider = provider

    def id(self):
        return self._id

    def name(self):
        return self._id

    def displayName(self):
        return self._id

    def group(self):
        return "test"

    def provider(self):
        return self._provider

    def parameterDefinitions(self):
        return []

    def outputDefinitions(self):
        return []

    def shortHelpString(self):
        return "test"

    def helpString(self):
        return "test"


public_provider = Provider("native", [])
private_provider = Provider("commercial", [])
public = Algorithm("native:buffer", public_provider)
private = Algorithm("commercial:private_algorithm", private_provider)
public_provider._algorithms.append(public)
private_provider._algorithms.append(private)


class Registry:
    def providers(self):
        return [public_provider, private_provider]

    def algorithms(self):
        return [public, private]

    def providerById(self, provider_id):
        return {"native": public_provider, "commercial": private_provider}.get(provider_id)

    def algorithmById(self, algorithm_id):
        return {public.id(): public, private.id(): private}.get(algorithm_id)


processing._get_processing_registry = lambda: Registry()
provider_ids = {item["id"] for item in processing.list_processing_providers({})}
assert provider_ids == {"native"}, provider_ids
listed = processing.list_processing_algorithms({})
assert [item["id"] for item in listed] == ["native:buffer"], listed
assert processing.get_algorithm_help({"algorithm_id": private.id()})["code"] == "PUBLIC_ALGORITHM_REQUIRED"
assert processing.run_processing_algorithm({"algorithm": private.id(), "parameters": {}})["code"] == "PUBLIC_ALGORITHM_REQUIRED"
assert processing.batch_process({"algorithm": private.id(), "inputs": [{}]})["code"] == "PUBLIC_ALGORITHM_REQUIRED"
assert processing.validate_processing_parameters({"algorithm": private.id(), "parameters": {}})["code"] == "PUBLIC_ALGORITHM_REQUIRED"
assert processing.get_algorithm_help({"algorithm_id": public.id()})["id"] == "native:buffer"
print("Processing public-provider surfaces: OK")
