from app.services.analytics.tools import infer_analytics_intent


def test_infer_highest_growth():
    operation, params = infer_analytics_intent("Which product has the highest sales growth?")
    assert operation == "highest_growth"
    assert params["limit"] == 5


def test_infer_mom_for_named_product():
    operation, params = infer_analytics_intent(
        "What is the month-on-month revenue growth for Cardivastin?"
    )
    assert operation == "month_on_month_revenue"
    assert params["product"] == "Cardivastin"
