import pytest
import allure
from math import inf, nan
from ecg_interpreter.consts.consts import LOW_HEART_RATE, HIGH_HEART_RATE, MAX_HEART_RATE
from ecg_interpreter.ecg.heart_rate_analyser import analyze_heart_rate
from ecg_interpreter.models.interpretation import Diagnosis

EXTREME_HEART_RATE = MAX_HEART_RATE + 0.001
NORMAL_HEART_RATE = 75

@allure.title("Проверка граничных значений ЧСС: {heart_rate}")
@pytest.mark.parametrize(
    "heart_rate, expected_diagnosis",
    [
        (LOW_HEART_RATE - 0.1, Diagnosis.BRADYCARDIA),
        (LOW_HEART_RATE, Diagnosis.NORMAL),
        (LOW_HEART_RATE + 0.1, Diagnosis.NORMAL),
        (NORMAL_HEART_RATE, Diagnosis.NORMAL),
        (HIGH_HEART_RATE - 0.1, Diagnosis.NORMAL),
        (HIGH_HEART_RATE, Diagnosis.NORMAL),
        (HIGH_HEART_RATE + 0.1, Diagnosis.TACHYCARDIA),
        (MAX_HEART_RATE, Diagnosis.TACHYCARDIA)
    ]
)
def test_analyze_heart_rate(heart_rate, expected_diagnosis):
    result = analyze_heart_rate(heart_rate)
    assert result == expected_diagnosis, f"Ожидался диагноз {expected_diagnosis}, получен {result}"

@allure.title("Проверка негативных сценариев: {invalid_heart_rate}")
@pytest.mark.parametrize(
    "invalid_heart_rate, message",
    [
        (None, "пустыми"),
        (-5, "отрицательным"),
        (-0.0001, "отрицательным"),
        (EXTREME_HEART_RATE, "невозможно"),
        (nan, "конечным"),
        (inf, "невозможно"),
        (-inf, "отрицательным")
    ]
)
def test_analyze_heart_rate_invalid(invalid_heart_rate, message):
    with pytest.raises(ValueError, match=message):
        analyze_heart_rate(invalid_heart_rate)