import pytest
import allure
from math import nan, inf
from ecg_interpreter.ecg.risk_analyser import risk_score
from ecg_interpreter.consts.consts import LOW_HEART_RATE, HIGH_HEART_RATE, MAX_HEART_RATE

NORMAL_SCORE = 0
INFARCTION_WITH_TACHYCARDIA_SCORE = 32 
ISCHEMIA_WITH_BRADYCARDIA_SCORE = 7.5
ARRHYTHMIA_WITH_TACHYCARDIA_SCORE = 7.0
SUSPECTED_INFARCTION_WITH_BRADYCARDIA_SCORE = 28.8 
PREVIOUS_INFARCTION_WITH_BRADYCARDIA_SCORE = 7.25
BRADYCARDIA_SCORE = 6
TACHYCARDIA_SCORE = 6
INFARCTION_WITH_NORMAL_HEART_RATE_SCORE = 0
EXTREME_HEART_RATE = MAX_HEART_RATE + 0.001
NORMAL_HEART_RATE = 75.0

@allure.feature("Анализ ЭКГ")
@allure.story("Расчёт риска")
@allure.title("Проверка вычисления риска для {fixture_name}")
@pytest.mark.parametrize(
        "fixture_name, expected",
        [
            ("normal_reading", NORMAL_SCORE),
            ("infarction_with_tachycardia_reading", INFARCTION_WITH_TACHYCARDIA_SCORE),
            ("ischemia_with_bradycardia_reading", ISCHEMIA_WITH_BRADYCARDIA_SCORE),
            ("bradycardia_reading", BRADYCARDIA_SCORE),
            ("tachycardia_reading", TACHYCARDIA_SCORE),
            ("infarction_reading", INFARCTION_WITH_NORMAL_HEART_RATE_SCORE),
            ("arrhythmia_with_tachycardia_reading", ARRHYTHMIA_WITH_TACHYCARDIA_SCORE),
            ("suspected_infarction_with_bradycardia", SUSPECTED_INFARCTION_WITH_BRADYCARDIA_SCORE),
            ("previous_infarction_with_bradycardia", PREVIOUS_INFARCTION_WITH_BRADYCARDIA_SCORE)
        ], ids=["normal", "infarction_with_tachycardia", "ischemia_with_bradycardia", "bradycardia", "tachycardia", 
                "infarction_normal", "arrhythmia_with_tachycardia", "suspected_inf_with_bradycardia", "previous_inf_with_bradycardia"]
)
def test_risk_score_calculation(request: pytest.FixtureRequest, fixture_name, expected):
    data = request.getfixturevalue(fixture_name)
    result = risk_score(data)
    assert result == pytest.approx(expected), (f"Ожидался показатель риска {expected}, получен {result}")

@allure.feature("Анализ ЭКГ")
@allure.story("Граничные значения ЧСС")
@allure.title("Проверка граничных значений: {heart_rate}")
@pytest.mark.parametrize(
    "heart_rate, expected",
    [
        (LOW_HEART_RATE - 0.1, 6),
        (LOW_HEART_RATE, 0),
        (LOW_HEART_RATE + 0.1, 0),
        (NORMAL_HEART_RATE, 0),
        (HIGH_HEART_RATE - 0.1, 0),
        (HIGH_HEART_RATE, 0),
        (HIGH_HEART_RATE + 0.1, 6),
        (MAX_HEART_RATE, 6)
    ]
)
def test_risk_score_boundaries(heart_rate, make_reading, expected):
    data = make_reading(heart_rate=heart_rate)
    result = risk_score(data)
    assert result == pytest.approx(expected), f"Ожидался показатель риска {expected}, получен {result}"

@allure.feature("Анализ ЭКГ")
@allure.story("Валидация некорректных данных")
@allure.title("Проверка негативных сценариев: {invalid_heart_rate}")
@pytest.mark.parametrize(
    "invalid_heart_rate, message",
    [
        (None, "пустыми"),
        (-0.0001, "отрицательным"),
        (EXTREME_HEART_RATE, "невозможно"),
        (nan, "конечным"),
        (inf, "невозможно"),
        (-inf, "отрицательным")
    ], ids=["none","negative", "impossible", "nan", "infinity", "negative_infinity"]
)
def test_risk_score_invalid_heart_rate(invalid_heart_rate, make_reading, message):
    data = make_reading(heart_rate=invalid_heart_rate)
    with pytest.raises(ValueError, match=message):
        risk_score(data)

@allure.feature("Анализ ЭКГ")
@allure.story("Валидация некорректных данных")
@allure.title("Пустой набор вызывает ValueError")
def test_risk_score_empty_data():
    with pytest.raises(ValueError, match="пустыми"):
        risk_score(None)