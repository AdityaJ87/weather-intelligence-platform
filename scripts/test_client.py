from scripts.metoffice_client import MetOfficeClient


def test_client():

    client = MetOfficeClient()

    try:
        content = client.fetch_dataset(
            parameter="Tmax",
            timescale="date",
            region="UK",
        )

        print("\nDownload successful!")
        print(f"Downloaded characters: {len(content)}")

        print("\nFirst 500 characters:")
        print(content[:500])

    finally:
        client.close()


if __name__ == "__main__":
    test_client()