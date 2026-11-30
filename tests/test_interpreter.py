import pytest
import allure
from ecg_interpreter.ecg.interpreter import interpret_ecg
from ecg_interpreter.models.interpretation import Diagnosis, Urgency

@allure.feature("Анализ ЭКГ")
@allure.story("Определение диагноза и срочности")
@allure.title("Проверка интерпретации ЭКГ: {fixture_name}")
@pytest.mark.parametrize(
    "fixture_name, expected_diagnosis, expected_urgency",
    [
        ("normal_reading", Diagnosis.NORMAL, Urgency.NONE),
        ("infarction_reading", Diagnosis.INFARCTION, Urgency.URGENT),
        ("suspected_infarction_reading", Diagnosis.SUSPECTED_INFARCTION, Urgency.URGENT),
        ("ischemia_reading", Diagnosis.ISCHEMIA, Urgency.PLANNED),
        ("arrhythmia_reading", Diagnosis.ARRHYTHMIA, Urgency.PLANNED),
        ("previous_infarction_reading", Diagnosis.PREVIOUS_INFARCTION, Urgency.PLANNED),
        ("bradycardia_reading", Diagnosis.BRADYCARDIA, Urgency.PLANNED),
        ("tachycardia_reading", Diagnosis.TACHYCARDIA, Urgency.PLANNED),
    ], ids=["normal", "infarction", "suspected_infarction", "ischemia", "arrhythmia", "previous_infarction", "bradycardia", "tachycardia"]
)
def test_interpret_ecg(request: pytest.FixtureRequest, fixture_name, expected_diagnosis, expected_urgency):
    data = request.getfixturevalue(fixture_name)
    result = interpret_ecg(data)
    assert result.diagnosis == expected_diagnosis, (f"Ожидался диагноз {expected_diagnosis}, получен {result.diagnosis}")
    assert result.urgency == expected_urgency, (f"Ожидался уровень срочности {expected_urgency}, получен {result.urgency}")

@allure.feature("Анализ ЭКГ")
@allure.story("Валидация некорректных данных")
@allure.title("Пустые данные вызывают ValueError")
def test_interpret_ecg_empty_data():
    with pytest.raises(ValueError, match="пустыми"):
        interpret_ecg(None)

@allure.feature("Анализ ЭКГ")
@allure.story("Приоритеты диагностических признаков")
@allure.title("Проверка приоритетов: {fixture_name}")
@pytest.mark.parametrize(
    "fixture_name, expected_diagnosis, expected_urgency",
    [
        ("ST_elevation_irregular_rhythm_reading", Diagnosis.SUSPECTED_INFARCTION, Urgency.URGENT),
        ("ST_depression_irregular_rhythm_reading", Diagnosis.ISCHEMIA, Urgency.PLANNED),
        ("irregular_rhythm_q_wave_reading", Diagnosis.ARRHYTHMIA, Urgency.PLANNED),
        ("q_wave_high_heart_rate_reading", Diagnosis.PREVIOUS_INFARCTION, Urgency.PLANNED),
    ], ids=["suspected_infarction", "ischemia", "arrhythmia", "previous_infarction"]
)
def test_interpret_ecg_priority(request: pytest.FixtureRequest, fixture_name, expected_diagnosis, expected_urgency):
    data = request.getfixturevalue(fixture_name)
    result = interpret_ecg(data)
    assert result.diagnosis == expected_diagnosis, (f"Ожидался диагноз {expected_diagnosis}, получен {result.diagnosis}")
    assert result.urgency == expected_urgency, (f"Ожидался уровень срочности {expected_urgency}, получен {result.urgency}")

@allure.feature("Анализ ЭКГ")
@allure.story("Граничные значения ЧСС")
@allure.title("Граничные значения ЧСС: {heart_rate}")
@pytest.mark.parametrize(
    "heart_rate, expected_diagnosis, expected_urgency",
    [
        (59.9, Diagnosis.BRADYCARDIA, Urgency.PLANNED),
        (60.0, Diagnosis.NORMAL, Urgency.NONE),
        (60.1, Diagnosis.NORMAL, Urgency.NONE),
        (99.99, Diagnosis.NORMAL, Urgency.NONE),
        (100.0, Diagnosis.NORMAL, Urgency.NONE),
        (100.1, Diagnosis.TACHYCARDIA, Urgency.PLANNED),
        (300.0, Diagnosis.TACHYCARDIA, Urgency.PLANNED)
    ]
)
def test_interpret_ecg_boundary(make_reading, heart_rate, expected_diagnosis, expected_urgency):
    reading = make_reading(heart_rate=heart_rate)
    result = interpret_ecg(reading)
    assert result.diagnosis == expected_diagnosis, (f"Ожидался диагноз {expected_diagnosis}, получен {result.diagnosis}")
    assert result.urgency == expected_urgency, (f"Ожидался уровень срочности {expected_urgency}, получен {result.urgency}")