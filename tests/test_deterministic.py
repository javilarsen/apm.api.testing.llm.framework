import pytest
from models.response_models.asset_template import AssetTemplate
from models.response_models.kpi import Kpi
from models.response_models.sensor_variables import SensorVariable
from models.response_models.display_graphs import DisplayGraphs
from models.response_models.failure_mode import FailureMode
from models.response_models.cause import Cause
from models.response_models.advice import Advice
from models.response_models.offline_condition import OfflineCondition
from services.uom_validator_services import validate_uom


@pytest.mark.api
class TestDeterministic:

    def test_result_contains_all_template_fields(self, shared_asset_template):
        raw_result = shared_asset_template["raw_result"]
        expected_fields = AssetTemplate.model_fields.keys()
        missing_fields = [field for field in expected_fields if field not in raw_result]
        assert not missing_fields, f"there are missing fields in the asset template: {missing_fields}"

    # KPI Tests

    def test_result_contains_expected_kpi_fields(self, shared_asset_template):
        raw_result = shared_asset_template["raw_result"]
        expected_kpi_fields = Kpi.model_fields.keys()
        kpis = raw_result.get("KPIs") or []
        assert kpis, "Expected at least one KPI in raw_result['KPIs']"
        missing_kpi_fields = [field for field in expected_kpi_fields if field not in kpis[0]]
        assert not missing_kpi_fields, f"there are missing KPI fields: {missing_kpi_fields}"

    def test_result_contains_especific_kpi(self, shared_asset_template):
        template_json = shared_asset_template["raw_result"]
        requested_kpis = shared_asset_template["request_metadata"]["inclusions"].get("kpi_names", [])
        generated_kpis = [k.get("name") for k in (template_json.get("KPIs") or [])]

        for kpi in requested_kpis:
            assert kpi in generated_kpis, f"The KPI: '{kpi}' is not found in the template."

    def test_result_no_contains_especific_kpi(self, shared_asset_template):
        template_json = shared_asset_template["raw_result"]
        excluded_kpis = shared_asset_template["request_metadata"]["exclusions"].get("kpi_names", [])
        generated_kpis = [kpi.get("name") for kpi in (template_json.get("KPIs") or [])]

        for kpi_name in excluded_kpis:
            assert kpi_name not in generated_kpis, (
                f"The KPI: '{kpi_name}' should not be found in the template. "
                f"Generated KPIs: {generated_kpis}"
            )

    # Sensor Variable Tests

    def test_result_contains_expected_sensor_variable_fields(self, shared_asset_template):
        raw_result = shared_asset_template["raw_result"]
        expected_sensor_variable_fields = SensorVariable.model_fields.keys()
        sensors = raw_result.get("sensorVariables") or []
        assert sensors, "Expected at least one sensor variable in raw_result['sensorVariables']"
        missing_sensor_variable_fields = [
            field for field in expected_sensor_variable_fields if field not in sensors[0]
        ]
        assert not missing_sensor_variable_fields, (
            f"there are missing sensor variable fields: {missing_sensor_variable_fields}"
        )

    def test_result_contains_especific_sensor_variables(self, shared_asset_template):
        template_json = shared_asset_template["raw_result"]
        sensor_names = shared_asset_template["request_metadata"]["inclusions"].get("sensor_names", [])
        generated_sensors = [sensor.get("name") for sensor in (template_json.get("sensorVariables") or [])]

        for sensor_name in sensor_names:
            assert sensor_name in generated_sensors, (
                f"The sensor variable: '{sensor_name}' is not found in the template. "
                f"Generated sensors: {generated_sensors}"
            )

    def test_result_no_contains_especific_sensor_variables(self, shared_asset_template):
        template_json = shared_asset_template["raw_result"]
        excluded_sensors = shared_asset_template["request_metadata"]["exclusions"].get("sensor_names", [])
        generated_sensors = [sensor.get("name") for sensor in (template_json.get("sensorVariables") or [])]

        for sensor_name in excluded_sensors:
            assert sensor_name not in generated_sensors, (
                f"The sensor variable: '{sensor_name}' should not be found in the template. "
                f"Generated sensors: {generated_sensors}"
            )

    def test_all_returned_uoms_are_valid(self, shared_asset_template):
        raw_result = shared_asset_template["raw_result"]
        validation_errors = []

        for sensor in raw_result.get("sensorVariables") or []:
            if not isinstance(sensor, dict):
                continue
            name = sensor.get("name", "<unknown sensor>")
            result = validate_uom(item_name=name, raw_uom=sensor.get("uom"))
            if not result.is_valid:
                validation_errors.append(f"sensorVariables[{name}]: {result.reason}")

        assert not validation_errors, (
            "Found invalid UoMs in response:\n" + "\n".join(validation_errors)
        )

    # Display Graph Tests

    def test_result_contains_expected_display_graph_fields(self, shared_asset_template):
        raw_result = shared_asset_template["raw_result"]
        expected_display_graph_fields = DisplayGraphs.model_fields.keys()
        graphs = raw_result.get("displayGraphs") or []
        assert graphs, "Expected at least one display graph in raw_result['displayGraphs']"
        missing_display_graph_fields = [
            field for field in expected_display_graph_fields if field not in graphs[0]
        ]
        assert not missing_display_graph_fields, (
            f"there are missing display graph fields: {missing_display_graph_fields}"
        )

    def test_result_contains_especific_display_graphs_characteristics(self, shared_asset_template):
        template_json = shared_asset_template["raw_result"]
        expected_characteristics = shared_asset_template["request_metadata"]["inclusions"].get(
            "display_graphs_caracteristics", []
        )
        display_graphs = template_json.get("displayGraphs") or []
        searchable_text = " ".join(
            str(val)
            for graph in display_graphs
            if isinstance(graph, dict)
            for val in graph.values()
            if val is not None
        ).lower()

        assert display_graphs, "Expected at least one display graph in raw_result['displayGraphs']"
        for characteristic in expected_characteristics:
            assert characteristic.lower() in searchable_text, (
                f"The display graph characteristic: '{characteristic}' was not found in displayGraphs. "
                f"Graphs returned: {display_graphs}"
            )

    # Failure Modes Tests

    def test_result_contains_expected_failure_modes_fields(self, shared_asset_template):
        raw_result = shared_asset_template["raw_result"]
        expected_failure_modes_fields = FailureMode.model_fields.keys()
        failure_modes = raw_result.get("failureModes") or []
        assert failure_modes, "Expected at least one failure mode in raw_result['failureModes']"
        missing_failure_modes_fields = [
            field for field in expected_failure_modes_fields if field not in failure_modes[0]
        ]
        assert not missing_failure_modes_fields, (
            f"there are missing failure modes fields: {missing_failure_modes_fields}"
        )

    def test_result_contains_especific_failure_modes(self, shared_asset_template):
        template_json = shared_asset_template["raw_result"]
        failure_modes_names = shared_asset_template["request_metadata"]["inclusions"].get("failure_modes", [])
        generated_failure_modes = [fm.get("name") for fm in (template_json.get("failureModes") or [])]

        for fm_name in failure_modes_names:
            assert fm_name in generated_failure_modes, (
                f"The failure mode: '{fm_name}' is not found in the template. "
                f"Generated failure modes: {generated_failure_modes}"
            )

    def test_result_no_contains_especific_failure_modes(self, shared_asset_template):
        template_json = shared_asset_template["raw_result"]
        excluded_fms = shared_asset_template["request_metadata"]["exclusions"].get("failure_modes", [])
        generated_failure_modes = [fm.get("name") for fm in (template_json.get("failureModes") or [])]

        for fm_name in excluded_fms:
            assert fm_name not in generated_failure_modes, (
                f"The failure mode: '{fm_name}' should not be found in the template. "
                f"Generated failure modes: {generated_failure_modes}"
            )

    # Causes and Advices Tests

    def test_causes_contains_expected_fields(self, shared_asset_template):
        raw_result = shared_asset_template["raw_result"]
        expected_causes_fields = Cause.model_fields.keys()
        failure_modes = raw_result.get("failureModes") or []
        causes = (failure_modes[0].get("causes") if failure_modes else None) or []
        assert causes, "Expected at least one cause in failureModes[0]['causes']"
        missing_causes_fields = [
            field for field in expected_causes_fields if field not in causes[0]
        ]
        assert not missing_causes_fields, f"there are missing causes fields: {missing_causes_fields}"

    def test_advice_contains_expected_fields(self, shared_asset_template):
        raw_result = shared_asset_template["raw_result"]
        expected_advice_fields = Advice.model_fields.keys()
        failure_modes = raw_result.get("failureModes") or []
        causes = (failure_modes[0].get("causes") if failure_modes else None) or []
        assert causes, "Expected at least one cause in failureModes[0]['causes']"
        advices = causes[0].get("advice") or []
        assert advices, "Expected at least one advice in causes[0]['advice']"
        missing_advice_fields = [
            field for field in expected_advice_fields if field not in advices[0]
        ]
        assert not missing_advice_fields, f"there are missing advice fields: {missing_advice_fields}"

    # Offline Condition Tests

    def test_result_contains_expected_offline_condition_fields(self, shared_asset_template):
        raw_result = shared_asset_template["raw_result"]
        expected_offline_condition_fields = OfflineCondition.model_fields.keys()

        offline_condition_obj = raw_result.get("offlineCondition")
        if isinstance(offline_condition_obj, list):
            offline_condition_obj = offline_condition_obj[0] if offline_condition_obj else {}

        assert isinstance(offline_condition_obj, dict) and offline_condition_obj, (
            "Expected 'offlineCondition' to be a non-empty dict in the asset template."
        )

        missing_offline_condition_fields = [
            field for field in expected_offline_condition_fields
            if field not in offline_condition_obj
        ]

        assert not missing_offline_condition_fields, (
            f"There are missing offline condition fields: {missing_offline_condition_fields}"
        )

    def test_result_contains_especific_offline_condition(self, shared_asset_template):
        template_json = shared_asset_template["raw_result"]
        requested_details = shared_asset_template["request_metadata"]["inclusions"].get(
            "offline_condition_details", []
        )

        offline_condition = template_json.get("offlineCondition")
        if isinstance(offline_condition, list):
            offline_condition = offline_condition[0] if offline_condition else {}

        searchable_text = " ".join(
            str(val)
            for val in (offline_condition.values() if isinstance(offline_condition, dict) else [])
            if val is not None
        ).lower()

        assert offline_condition, "Expected 'offlineCondition' to be present and non-empty in the template."
        for detail in requested_details:
            assert detail.lower() in searchable_text, (
                f"The offline condition detail: '{detail}' was not found in offlineCondition. "
                f"Offline condition returned: {offline_condition}"
            )