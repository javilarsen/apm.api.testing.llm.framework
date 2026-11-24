import json
import pytest

from models.request_models import AssetTemplateRequest
from models.response_models.asset_template import AssetTemplate
from models.response_models.kpi import Kpi
from models.response_models.sensor_variables import SensorVariable
from models.response_models.display_graphs import DisplayGraphs
from models.response_models.failure_mode import FailureMode
from models.response_models.offline_condition import OfflineCondition
from models.response_models.extended import Extended
from models.response_models.contribution_info import ContributionInfo
from models.response_models.cause import Cause
from models.response_models.advice import Advice
from models.response_models.factor import Factor
from services.uom_validator_services import validate_uom


def _parse_raw_result(raw_result):
    return json.loads(raw_result) if isinstance(raw_result, str) else raw_result


# Factory fixture to simulate the request against asset_client and return request + response data
@pytest.fixture
def generate_raw_asset_template_data(asset_client):
    def _generate(config=None):
        config = config or {}
        equipment_name = config.get("equipment_name", "Motor")

        inclusions = config.get("inclusions", {})
        exclusions = config.get("exclusions", {})

        sections = inclusions.get("sections", [])
        kpi_names = inclusions.get("kpi_names", [])
        sensor_names = inclusions.get("sensor_names", [])
        failure_modes = inclusions.get("failure_modes", [])
        display_graphs_caracteristics = inclusions.get("display_graphs_caracteristics", [])

        excluded_sections = exclusions.get("sections", [])
        excluded_kpi_names = exclusions.get("kpi_names", [])
        excluded_sensor_names = exclusions.get("sensor_names", [])
        excluded_failure_modes = exclusions.get("failure_modes", [])
        excluded_display_graphs_caracteristics = exclusions.get("display_graphs_caracteristics", [])

        phase_text = f"Please, generate an asset template for the next equipment: {equipment_name}."

        def build_phrases(data_dict, templates):
            phrases = []
            for key, template in templates.items():
                values = data_dict.get(key, [])
                if values:
                    phrases.append(template.format(", ".join(values)))
            return " ".join(phrases)

        inclusion_templates = {
            "sections": "It must contain the following sections: {}.",
            "kpi_names": "The KPIs that I need are: {}.",
            "sensor_names": "The sensors that I need are: {}.",
            "failure_modes": "The failure modes that I need are: {}.",
            "display_graphs_caracteristics": "The display graphs characteristics that I need are: {}."
        }

        exclusion_templates = {
            "sections": "It must NOT contain the following sections: {}.",
            "kpi_names": "Please exclude the following KPIs: {}.",
            "sensor_names": "Please exclude the following sensors: {}.",
            "failure_modes": "Please exclude the following failure modes: {}.",
            "display_graphs_caracteristics": "Please exclude the following display graphs characteristics: {}."
        }

        inc_text = build_phrases(inclusions, inclusion_templates)
        exc_text = build_phrases(exclusions, exclusion_templates)

        if inc_text:
            phase_text += f" {inc_text}"
        if exc_text:
            phase_text += f" {exc_text}"

        request_data = AssetTemplateRequest(
            equipment_name=equipment_name,
            phase_text=phase_text
        )
        raw_result = _parse_raw_result(asset_client.generate_asset_template(request_data))

        return {
            "raw_result": raw_result,
            "phase_text": phase_text,
            "input_config": {
                "equipment_name": equipment_name,
                "sections": sections,
                "kpi_names": kpi_names,
                "sensor_names": sensor_names,
                "failure_modes": failure_modes,
                "display_graphs": display_graphs_caracteristics
            },
            "exclusions": {
                "sections": excluded_sections,
                "kpi_names": excluded_kpi_names,
                "sensor_names": excluded_sensor_names,
                "failure_modes": excluded_failure_modes,
                "display_graphs": excluded_display_graphs_caracteristics
            }
        }

    return _generate


@pytest.mark.api
class TestDeterministic:

    def test_result_contains_all_template_fields(self, generate_raw_asset_template_data):
        raw_result = generate_raw_asset_template_data()["raw_result"]
        expected_fields = AssetTemplate.model_fields.keys()
        missing_fields = [field for field in expected_fields if field not in raw_result]
        assert not missing_fields, f"there are missing fields in the asset template: {missing_fields}"

    # KPI Tests

    def test_result_contains_expected_kpi_fields(self, generate_raw_asset_template_data):
        raw_result = generate_raw_asset_template_data()["raw_result"]
        expected_kpi_fields = Kpi.model_fields.keys()
        kpis = raw_result.get("KPIs") or []
        assert kpis, "Expected at least one KPI in raw_result['KPIs']"
        missing_kpi_fields = [field for field in expected_kpi_fields if field not in kpis[0]]
        assert not missing_kpi_fields, f"there are missing KPI fields: {missing_kpi_fields}"

    def test_result_contains_especific_kpi(self, generate_raw_asset_template_data):
        kpis_name = ["BearingTempMargin", "BearingTempUtilization"]
        result = generate_raw_asset_template_data({
            "equipment_name": "Motor",
            "inclusions": {
                "sections": ["kpi"],
                "kpi_names": kpis_name
            }
        })
        template_json = result["raw_result"]
        config = result["input_config"]
        generated_kpis = [k.get("name") for k in (template_json.get("KPIs") or [])]

        for kpi in config["kpi_names"]:
            assert kpi in generated_kpis, f"The KPI: '{kpi}' is not found in the template."

    def test_result_no_contains_especific_kpi(self, generate_raw_asset_template_data):
        # Arrange
        excluded_kpi_names = ["BearingTempMargin", "BearingTempUtilization"]

        result = generate_raw_asset_template_data({
            "equipment_name": "Motor",
            "exclusions": {
                "kpi_names": excluded_kpi_names
            }
        })

        template_json = result["raw_result"]
        excluded_kpis = result["exclusions"]["kpi_names"]

        # Act
        generated_kpis = [
            kpi.get("name")
            for kpi in (template_json.get("KPIs") or [])
        ]

        # Assert
        for kpi_name in excluded_kpis:
            assert kpi_name not in generated_kpis, (
                f"The KPI: '{kpi_name}' should not be found in the template. "
                f"Generated KPIs: {generated_kpis}"
            )

    # Sensor Variable Tests

    def test_result_contains_expected_sensor_variable_fields(self, generate_raw_asset_template_data):
        raw_result = generate_raw_asset_template_data()["raw_result"]
        expected_sensor_variable_fields = SensorVariable.model_fields.keys()
        sensors = raw_result.get("sensorVariables") or []
        assert sensors, "Expected at least one sensor variable in raw_result['sensorVariables']"
        missing_sensor_variable_fields = [
            field for field in expected_sensor_variable_fields if field not in sensors[0]
        ]
        assert not missing_sensor_variable_fields, (
            f"there are missing sensor variable fields: {missing_sensor_variable_fields}"
        )

    def test_result_contains_especific_sensor_variables(self, generate_raw_asset_template_data):
        # Arrange
        sensor_names = ["Bearing Temperature", "Bearing Vibration", "Flow"]

        result = generate_raw_asset_template_data({
            "equipment_name": "Motor",
            "inclusions": {
                "sections": ["sensors"],
                "sensor_names": sensor_names
            }
        })

        template_json = result["raw_result"]
        config = result["input_config"]

        # Act
        generated_sensors = [
            sensor.get("name")
            for sensor in (template_json.get("sensorVariables") or [])
        ]

        # Assert
        for sensor_name in config["sensor_names"]:
            assert sensor_name in generated_sensors, (
                f"The sensor variable: '{sensor_name}' is not found in the template. "
                f"Generated sensors: {generated_sensors}"
            )

    def test_result_no_contains_especific_sensor_variables(self, generate_raw_asset_template_data):
        # Arrange
        excluded_sensor_names = ["Bearing Temperature", "Bearing Vibration", "Flow"]

        result = generate_raw_asset_template_data({
            "equipment_name": "Motor",
            "exclusions": {
                "sensor_names": excluded_sensor_names
            }
        })

        template_json = result["raw_result"]
        excluded_sensors = result["exclusions"]["sensor_names"]

        # Act
        generated_sensors = [
            sensor.get("name")
            for sensor in (template_json.get("sensorVariables") or [])
        ]

        # Assert
        for sensor_name in excluded_sensors:
            assert sensor_name not in generated_sensors, (
                f"The sensor variable: '{sensor_name}' should not be found in the template. "
                f"Generated sensors: {generated_sensors}"
            )

    def test_all_returned_uoms_are_valid(self, generate_raw_asset_template_data):
        # Arrange
        raw_result = generate_raw_asset_template_data()["raw_result"]
        validation_errors = []

        # Act - Revisar UoMs en sensorVariables
        for sensor in raw_result.get("sensorVariables") or []:
            if not isinstance(sensor, dict):
                continue
            name = sensor.get("name", "<unknown sensor>")
            result = validate_uom(item_name=name, raw_uom=sensor.get("uom"))
            if not result.is_valid:
                validation_errors.append(f"sensorVariables[{name}]: {result.reason}")

        # Assert
        assert not validation_errors, (
            "Found invalid UoMs in response:\n" + "\n".join(validation_errors)
        )

    # Display Graph Tests

    def test_result_contains_expected_display_graph_fields(self, generate_raw_asset_template_data):
        raw_result = generate_raw_asset_template_data()["raw_result"]
        expected_display_graph_fields = DisplayGraphs.model_fields.keys()
        graphs = raw_result.get("displayGraphs") or []
        assert graphs, "Expected at least one display graph in raw_result['displayGraphs']"
        missing_display_graph_fields = [
            field for field in expected_display_graph_fields if field not in graphs[0]
        ]
        assert not missing_display_graph_fields, (
            f"there are missing display graph fields: {missing_display_graph_fields}"
        )

    def test_result_contains_especific_display_graphs_characteristics(self, generate_raw_asset_template_data):
        # Arrange
        requested_characteristics = ["Trend", "Spectrum"]

        result = generate_raw_asset_template_data({
            "equipment_name": "Motor",
            "inclusions": {
                "sections": ["Display Graphs"],
                "display_graphs_caracteristics": requested_characteristics
            }
        })

        template_json = result["raw_result"]
        expected_characteristics = result["input_config"]["display_graphs"]

        # Act
        display_graphs = template_json.get("displayGraphs") or []
        searchable_text = " ".join(
            str(val)
            for graph in display_graphs
            if isinstance(graph, dict)
            for val in graph.values()
            if val is not None
        ).lower()

        # Assert
        assert display_graphs, "Expected at least one display graph in raw_result['displayGraphs']"
        for characteristic in expected_characteristics:
            assert characteristic.lower() in searchable_text, (
                f"The display graph characteristic: '{characteristic}' was not found in displayGraphs. "
                f"Graphs returned: {display_graphs}"
            )

    # Failure Modes Tests

    def test_result_contains_expected_failure_modes_fields(self, generate_raw_asset_template_data):
        raw_result = generate_raw_asset_template_data()["raw_result"]
        expected_failure_modes_fields = FailureMode.model_fields.keys()
        failure_modes = raw_result.get("failureModes") or []
        assert failure_modes, "Expected at least one failure mode in raw_result['failureModes']"
        missing_failure_modes_fields = [
            field for field in expected_failure_modes_fields if field not in failure_modes[0]
        ]
        assert not missing_failure_modes_fields, (
            f"there are missing failure modes fields: {missing_failure_modes_fields}"
        )

    def test_result_contains_especific_failure_modes(self, generate_raw_asset_template_data):
        # Arrange
        failure_modes_names = [
            "Bearing Overheating",
            "Excessive Bearing Vibration",
            "Insufficient Pump Discharge Pressure"
        ]

        result = generate_raw_asset_template_data({
            "equipment_name": "Motor",
            "inclusions": {
                "sections": ["failureModes"],
                "failure_modes": failure_modes_names
            }
        })

        template_json = result["raw_result"]
        config = result["input_config"]

        # Act
        generated_failure_modes = [
            fm.get("name")
            for fm in (template_json.get("failureModes") or [])
        ]

        # Assert
        for fm_name in config["failure_modes"]:
            assert fm_name in generated_failure_modes, (
                f"The failure mode: '{fm_name}' is not found in the template. "
                f"Generated failure modes: {generated_failure_modes}"
            )

    def test_result_no_contains_especific_failure_modes(self, generate_raw_asset_template_data):
        # Arrange
        excluded_failure_modes = [
            "Bearing Overheating",
            "Excessive Bearing Vibration",
            "Insufficient Pump Discharge Pressure"
        ]

        result = generate_raw_asset_template_data({
            "equipment_name": "Motor",
            "exclusions": {
                "failure_modes": excluded_failure_modes
            }
        })

        template_json = result["raw_result"]
        excluded_fms = result["exclusions"]["failure_modes"]

        # Act
        generated_failure_modes = [
            fm.get("name")
            for fm in (template_json.get("failureModes") or [])
        ]

        # Assert
        for fm_name in excluded_fms:
            assert fm_name not in generated_failure_modes, (
                f"The failure mode: '{fm_name}' should not be found in the template. "
                f"Generated failure modes: {generated_failure_modes}"
            )

    # Causes and Advices Tests

    def test_causes_contains_expected_fields(self, generate_raw_asset_template_data):
        raw_result = generate_raw_asset_template_data()["raw_result"]
        expected_causes_fields = Cause.model_fields.keys()
        failure_modes = raw_result.get("failureModes") or []
        causes = (failure_modes[0].get("causes") if failure_modes else None) or []
        assert causes, "Expected at least one cause in failureModes[0]['causes']"
        missing_causes_fields = [
            field for field in expected_causes_fields if field not in causes[0]
        ]
        assert not missing_causes_fields, f"there are missing causes fields: {missing_causes_fields}"

    def test_advice_contains_expected_fields(self, generate_raw_asset_template_data):
        raw_result = generate_raw_asset_template_data()["raw_result"]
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

    def test_result_contains_expected_offline_condition_fields(self, generate_raw_asset_template_data):
        # Arrange
        raw_result = generate_raw_asset_template_data({
            "equipment_name": "Motor",
            "inclusions": {
                "sections": ["offlineCondition"]
            }
        })["raw_result"]

        expected_offline_condition_fields = OfflineCondition.model_fields.keys()

        # Act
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

        # Assert
        assert not missing_offline_condition_fields, (
            f"There are missing offline condition fields: {missing_offline_condition_fields}"
        )

    def test_result_contains_especific_offline_condition(self, generate_raw_asset_template_data):
        # Arrange
        requested_details = ["Stopped", "Zero Speed"]

        result = generate_raw_asset_template_data({
            "equipment_name": "Motor",
            "inclusions": {
                "sections": ["offlineCondition"],
                "offline_condition_details": requested_details
            }
        })

        template_json = result["raw_result"]

        # Act
        offline_condition = template_json.get("offlineCondition")
        if isinstance(offline_condition, list):
            offline_condition = offline_condition[0] if offline_condition else {}

        searchable_text = " ".join(
            str(val)
            for val in (offline_condition.values() if isinstance(offline_condition, dict) else [])
            if val is not None
        ).lower()

        # Assert
        assert offline_condition, "Expected 'offlineCondition' to be present and non-empty in the template."
        for detail in requested_details:
            assert detail.lower() in searchable_text, (
                f"The offline condition detail: '{detail}' was not found in offlineCondition. "
                f"Offline condition returned: {offline_condition}"
            )