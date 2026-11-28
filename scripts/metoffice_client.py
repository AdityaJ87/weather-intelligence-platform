import requests

from scripts.config import (
    METOFFICE_BASE_URL,
    REQUEST_TIMEOUT,
    RAW_DATA_DIR,
)


class MetOfficeClient:

    def __init__(self):
        self.session = requests.Session()

        self.session.headers.update({
            "User-Agent": "FarmSetu-Weather-Intelligence/1.0"
        })

    def build_url(self, parameter, timescale, region):

        parameter = parameter.strip()
        timescale = timescale.strip()
        region = region.strip()

        return (
            f"{METOFFICE_BASE_URL}/"
            f"{parameter}/{timescale}/{region}.txt"
        )

    def fetch_dataset(
        self,
        parameter="Tmax",
        timescale="date",
        region="UK",
        save=True,
    ):

        url = self.build_url(parameter, timescale, region)

        print(f"Fetching dataset: {url}")

        try:
            response = self.session.get(
                url,
                timeout=REQUEST_TIMEOUT,
            )

            response.raise_for_status()

            content = response.text

            if not content.strip():
                raise ValueError("Downloaded dataset is empty.")

            if save:

                filename = (
                    f"{parameter}_{timescale}_{region}.txt"
                )

                filepath = RAW_DATA_DIR / filename

                filepath.write_text(
                    content,
                    encoding="utf-8"
                )

                print(f"Raw dataset saved: {filepath}")

            return content

        except requests.RequestException as error:

            raise RuntimeError(
                f"Met Office download failed: {error}"
            ) from error

    def close(self):
        self.session.close()