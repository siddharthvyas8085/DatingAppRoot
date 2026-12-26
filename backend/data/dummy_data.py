"""Create fictional dating profiles from Unsplash photo page URLs.

The downloaded people are not real accounts. Filenames and profile names are
invented, and the original photographer remains attributed in profiles.csv.
Check https://unsplash.com/license before reuse.
"""

import argparse
import csv
import html
import re
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

OUTPUT = Path(__file__).resolve().parent / "dummy_images"
DEFAULT_LINK = (
    "https://unsplash.com/photos/woman-in-red-top-crouching-4cCbxdO_7zM"
)

SOURCE_METADATA = {
    "https://www.pexels.com/photo/stylish-young-woman-in-an-urban-setting-29092277/": {
        "title": "Charming young woman in black attire posing outdoors",
        "photographer": "G T G T",
        "image_url": "https://images.pexels.com/photos/29092277/pexels-photo-29092277.jpeg?cs=srgb&dl=pexels-g-t-1401056130-29092277.jpg&fm=jpg",
        "license_url": "https://www.pexels.com/license/",
    },
    "https://www.pexels.com/photo/young-woman-in-a-wool-coat-19768568/": {
        "title": "Woman in a wool coat posing indoors",
        "photographer": "Rohit Sharma",
        "image_url": "https://images.pexels.com/photos/19768568/pexels-photo-19768568.jpeg?cs=srgb&dl=pexels-rohit-sharma-1230131-19768568.jpg&fm=jpg",
        "license_url": "https://www.pexels.com/license/",
    },
    "https://www.pexels.com/photo/smiling-woman-in-traditional-kerala-saree-indoors-39180811/": {
        "title": "Young woman in traditional Kerala saree",
        "photographer": "Adarsh Mp",
        "image_url": "https://images.pexels.com/photos/39180811/pexels-photo-39180811.jpeg?cs=srgb&dl=pexels-adarsh-mp-39180811.jpg&fm=jpg",
        "license_url": "https://www.pexels.com/license/",
    },
    "https://www.pexels.com/photo/portrait-of-young-woman-in-ranchi-outdoors-39625565/": {
        "title": "Candid portrait of a young woman in Ranchi",
        "photographer": "Satyam Pixels",
        "image_url": "https://images.pexels.com/photos/39625565/pexels-photo-39625565.jpeg?cs=srgb&dl=pexels-satyampixels-39625565.jpg&fm=jpg",
        "license_url": "https://www.pexels.com/license/",
    },
    "https://www.pexels.com/photo/portrait-of-young-woman-on-a-road-in-black-and-white-18436827/": {
        "title": "Black and white portrait of a young woman at night",
        "photographer": "Dolon Mahish",
        "image_url": "https://images.pexels.com/photos/18436827/pexels-photo-18436827.jpeg?cs=srgb&dl=pexels-dolon-mahish-721220765-18436827.jpg&fm=jpg",
        "license_url": "https://www.pexels.com/license/",
    },
    "https://www.pexels.com/photo/woman-in-a-yellow-dress-leaning-on-a-concrete-fence-13770707/": {
        "title": "Woman in a yellow dress in Mumbai",
        "photographer": "INS Vikrant",
        "image_url": "https://images.pexels.com/photos/13770707/pexels-photo-13770707.jpeg?cs=srgb&dl=pexels-ins-vikrant-113004923-13770707.jpg&fm=jpg",
        "license_url": "https://www.pexels.com/license/",
    },
    "https://www.pexels.com/photo/portrait-of-a-woman-posing-in-a-city-17317678/": {
        "title": "Elegant woman in a city",
        "photographer": "Settlemania",
        "image_url": "https://images.pexels.com/photos/17317678/pexels-photo-17317678.jpeg?cs=srgb&dl=pexels-settlemania-17317678.jpg&fm=jpg",
        "license_url": "https://www.pexels.com/license/",
    },
    "https://www.pexels.com/photo/portrait-of-a-woman-in-nature-with-monochrome-effect-30152661/": {
        "title": "Monochrome South Asian woman in nature",
        "photographer": "M Kamran Arvi",
        "image_url": "https://images.pexels.com/photos/30152661/pexels-photo-30152661.jpeg?cs=srgb&dl=pexels-m-kamran-arvi-513966029-30152661.jpg&fm=jpg",
        "license_url": "https://www.pexels.com/license/",
    },
    "https://www.pexels.com/photo/portrait-of-woman-in-green-field-at-sunset-34514494/": {
        "title": "Woman in a green field at sunset",
        "photographer": "Ventarafilms",
        "image_url": "https://images.pexels.com/photos/34514494/pexels-photo-34514494.jpeg?cs=srgb&dl=pexels-ventarafilms-34514494.jpg&fm=jpg",
        "license_url": "https://www.pexels.com/license/",
    },
    DEFAULT_LINK: {
        "title": "A woman in a red top and black pants crouching on a path",
        "photographer": "@its_arunprakash",
        "image_url": "https://images.unsplash.com/photo-1622782045716-a05bcc4f5ae8?q=80&w=387&auto=format&fit=crop&ixlib=rb-4.1.0&ixid=NHwxMjA3fDA%3D",
    },
}

FICTIONAL_PROFILES = [
    ("Ananya", "1996-08-14", "Woman", "Coffee, long walks, and good conversations.", "Designer", "Mysuru"),
    ("Priya", "1998-02-20", "Woman", "Curious about books, music, and weekend trips.", "Teacher", "Bengaluru"),
    ("Meera", "1994-11-05", "Woman", "Food, art, nature, and thoughtful people.", "Photographer", "Pune"),
    ("Isha", "1997-04-12", "Woman", "Books, weekend drives, and peaceful evenings.", "Architect", "Kochi"),
    ("Kavya", "1995-09-23", "Woman", "Music, travel, and honest conversations.", "Product Manager", "Mumbai"),
    ("Naina", "1999-06-08", "Woman", "Fitness, culture, and trying new cuisines.", "Marketing Analyst", "Delhi"),
    ("Sana", "1997-12-17", "Woman", "Nature, photography, and slow weekends.", "Content Designer", "Ranchi"),
    ("Riya", "1996-03-28", "Woman", "Art, theatre, and thoughtful company.", "UX Designer", "Kolkata"),
    ("Tara", "1998-10-03", "Woman", "Sunsets, travel, and simple moments.", "Lawyer", "Hyderabad"),
]


def fetch_bytes(url: str, timeout: int = 30):
    request = Request(url, headers={"User-Agent": "DatingApp-DummyData/1.0"})
    with urlopen(request, timeout=timeout) as response:
        return response.read(), response.headers


def get_page_metadata(page_url: str) -> dict:
    content, _headers = fetch_bytes(page_url)
    text = content.decode("utf-8", errors="replace")

    def meta(property_name: str) -> str:
        pattern = rf'<meta[^>]+(?:property|name)=["\'](?:og:{property_name}|twitter:{property_name}|description)["\'][^>]+content=["\']([^"\']+)'
        match = re.search(pattern, text, re.IGNORECASE)
        return html.unescape(match.group(1)) if match else ""

    image_url = meta("image")
    if not image_url:
        image_match = re.search(r'<img[^>]+src=["\'](https://images\.unsplash\.com[^"\']+)', text)
        if image_match:
            image_url = html.unescape(image_match.group(1))

    title = meta("title")
    description = meta("description")

    photographer = "@its_arunprakash"
    author_match = re.search(r"@([a-zA-Z0-9_-]+)", description)
    if author_match:
        photographer = f"@{author_match.group(1)}"

    return {
        "title": title,
        "description": description,
        "photographer": photographer,
        "image_url": image_url,
    }


def download_image(image_url: str, destination: Path) -> bool:
    if not image_url:
        return False

    if "?" in image_url:
        download_url = re.sub(r"([?&])w=[^&]*", r"\1w=800", image_url)
    else:
        download_url = f"{image_url}?w=800&fit=crop&crop=faces"

    content, headers = fetch_bytes(download_url)
    content_type = headers.get("Content-Type", "")
    if not content_type.lower().startswith("image/"):
        raise ValueError("Source URL did not return an image")

    destination.write_bytes(content)
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Create fictional profiles from Unsplash photos")
    parser.add_argument("--link", action="append", default=[], help="Unsplash photo page URL")
    parser.add_argument("--pexels-link", action="append", default=[], help="Pexels photo page URL")
    parser.add_argument("--image-url", action="append", default=[], help="Direct Unsplash CDN image URL")
    parser.add_argument("--photographer", action="append", default=[], help="Photographer attribution for a matching --image-url")
    parser.add_argument("--profile-count", type=int, default=None, help="Number of profiles to generate")
    args = parser.parse_args()

    links = list(args.link) + list(args.pexels_link)
    if not links:
        links = [DEFAULT_LINK]
    direct_image_urls = list(args.image_url)
    profile_count = args.profile_count if args.profile_count is not None else len(links)
    if profile_count < 1:
        parser.error("--profile-count must be at least 1")

    OUTPUT.mkdir(parents=True, exist_ok=True)
    profile_rows = []
    image_rows = []

    for index, page_url in enumerate(links[:profile_count]):
        profile = FICTIONAL_PROFILES[index % len(FICTIONAL_PROFILES)]
        name, date_of_birth, gender, bio, occupation, city = profile

        try:
            metadata = SOURCE_METADATA.get(page_url)
            if metadata:
                image_url = metadata["image_url"]
            elif index < len(direct_image_urls):
                image_url = direct_image_urls[index]
                metadata = {
                    "title": "Fictional dating profile image",
                    "photographer": (
                        args.photographer[index]
                        if index < len(args.photographer)
                        else "Unsplash photographer"
                    ),
                }
            else:
                metadata = get_page_metadata(page_url)
                image_url = metadata["image_url"]
            filename = f"dummy_profile_{index + 1:02d}.jpg"
            destination = OUTPUT / filename

            if not download_image(image_url, destination):
                raise ValueError("No downloadable source image URL found")

            profile_rows.append({
                "name": name,
                "date_of_birth": date_of_birth,
                "gender": gender,
                "bio": bio,
                "occupation": occupation,
                "city": city,
                "profile_image_url": str(destination.resolve()),
                "is_test_data": "true",
                "source_url": page_url,
                "license_url": metadata.get("license_url", "https://unsplash.com/license"),
                "photographer": metadata["photographer"],
            })

            image_rows.append({
                "filename": filename,
                "fictional_label": name,
                "source_url": page_url,
                "image_url": image_url,
                "license_url": metadata.get("license_url", "https://unsplash.com/license"),
                "photographer": metadata["photographer"],
            })
            print(f"OK {filename} -> {name}")
        except (HTTPError, URLError, ValueError, OSError) as exc:
            print(f"FAIL {page_url}: {exc}")

        time.sleep(0.5)

    profile_fields = [
        "name", "date_of_birth", "gender", "bio", "occupation", "city",
        "profile_image_url", "is_test_data", "source_url", "license_url", "photographer",
    ]
    with (OUTPUT / "profiles.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=profile_fields)
        writer.writeheader()
        writer.writerows(profile_rows)

    image_fields = [
        "filename", "fictional_label", "source_url", "image_url", "license_url", "photographer",
    ]
    with (OUTPUT / "images.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=image_fields)
        writer.writeheader()
        writer.writerows(image_rows)

    print(f"Created {len(profile_rows)} fictional profiles in {OUTPUT / 'profiles.csv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
