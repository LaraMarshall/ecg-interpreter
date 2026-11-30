import pytest
import allure
from math import inf, nan
from ecg_interpreter.consts.consts import LOW_HEART_RATE, HIGH_HEART_RATE, MAX_HEART_RATE
from ecg_interpreter.ecg.heart_rate_analyser import analyze_heart_rate, average_heart_rate, heart_rate_range
from ecg_interpreter.models.interpretation import Diagnosis

EXTREME_HEART_RATE = MAX_HEART_RATE + 0.001
NORMAL_HEART_RATE = 75.0

@allure.feature("Анализ ЭКГ")
@allure.story("Классификация ЧСС")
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

@allure.feature("Анализ ЭКГ")
@allure.story("Классификация ЧСС")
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
    ], ids=["none","negative_integer", "negative_fraction", "impossible", "nan", "infinity", "negative_infinity"]
)
def test_analyze_heart_rate_invalid(invalid_heart_rate, message):
    with pytest.raises(ValueError, match=message):
        analyze_heart_rate(invalid_heart_rate)

@allure.feature("Анализ ЭКГ")
@allure.story("Расчёт средней ЧСС")
@allure.title("Проверка среднего значения ЧСС для {heart_rates_dataset}")
@pytest.mark.parametrize(
        "heart_rates_dataset, expected",
        [
            ([60, 80, 100], 80.0),
            ([75], 75.0),
            ([60.5, 80.5], 70.5),
            ([60, 60, 60], 60.0),
            ([0, 0, 0], 0.0)
        ], ids=["several", "single", "fractional", "same", "zero"]
)
def test_average_heart_rate(heart_rates_dataset, make_dataset, expected):
    dataset = make_dataset(heart_rates_dataset)
    result = average_heart_rate(dataset)
    assert result == pytest.approx(expected), f"Для ЧСС {heart_rates_dataset}, ожидалось среднее {expected}, получено {result}"

@allure.feature("Анализ ЭКГ")
@allure.story("Расчёт средней ЧСС")
@allure.title("Пустой датасет вызывает ValueError: расчёт среднего значения ЧСС")
def test_average_heart_rate_empty_data(make_dataset):
    dataset = make_dataset([])
    with pytest.raises(ValueError, match="пустым"):
        average_heart_rate(dataset)

@allure.feature("Анализ ЭКГ")
@allure.story("Расчёт диапазона ЧСС")
@allure.title("Проверка диапазона ЧСС для {heart_rates_dataset}")
@pytest.mark.parametrize(
        "heart_rates_dataset, expected",
        [
            ([60, 80, 100], (60, 100)),
            ([75, 75, 75], (75, 75)),
            ([75], (75, 75)),
            ([60.5, 75.5, 80.5], (60.5, 80.5)),
            ([50, 30, 45], (30, 50))
        ], ids=["different", "same", "single", "fractional", "unsorted"]
)
def test_heart_rate_range(heart_rates_dataset, make_dataset, expected):
    dataset = make_dataset(heart_rates_dataset)
    result = heart_rate_range(dataset)
    assert result == expected, f"Для ЧСС {heart_rates_dataset}, ожидался диапазон {expected}, получено {result}"

@allure.feature("Анализ ЭКГ")
@allure.story("Расчёт диапазона ЧСС")
@allure.title("Пустой датасет вызывает ValueError: расчёт диапазона ЧСС")
def test_heart_rate_range_empty_data(make_dataset):
    dataset = make_dataset([])
    with pytest.raises(ValueError):
        heart_rate_range(dataset)