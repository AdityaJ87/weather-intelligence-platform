
from scripts.data_parser import MetOfficeParser


def test_parser():

    sample_data = """
    Sample Met Office Dataset
    Source: Test
    Monthly and annual values
    Test metadata
    Additional metadata
    year jan feb mar apr may jun jul aug sep oct nov dec win spr sum aut ann
    2020 7.2 6.8 8.1 10.2 12.3 15.4 17.1 16.8 14.2 11.0 8.5 6.2 6.5 9.8 16.5 11.2 11.5
    2021 8.0 --- 9.0 11.0 13.0 16.0 18.0 17.0 15.0 12.0 9.0 7.0 7.0 10.0 17.0 12.0 12.0
    """

    parser = MetOfficeParser()

    df = parser.parse(sample_data)

    assert len(df) == 33
    assert df["year"].min() == 2020
    assert df["year"].max() == 2021

    feb_2021 = df[
        (df["year"] == 2021) &
        (df["period"] == "feb")
    ]

    assert feb_2021.empty

    assert "monthly" in df["period_type"].values
    assert "seasonal" in df["period_type"].values
    assert "annual" in df["period_type"].values

    print("All parser tests passed!")


if __name__ == "__main__":
    test_parser()
