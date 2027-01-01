
import csv
import re
from playwright.sync_api import sync_playwright
from pathlib import Path
from urllib.parse import quote
from location_filter import check_location
from job_filter import check_job_relevance
from email_extractor import extract_emails
from recruiter_extractor import extract_recruiter_name

SESSION_FILE = "session.json"

keywords = [
    "Java Developer C2C",
    "Java Developer Bench",
    "Java Developer Sales",
    "Java Developer W2",
    "Java Developer Full-Time",
    "Java Developer Hotlist"
]


def search_linkedin():

    if not Path(SESSION_FILE).exists():
        print("Please login first.")
        return

    with sync_playwright() as p:

        browser = p.chromium.launch(headless=False)

        context = browser.new_context(
            storage_state=SESSION_FILE
        )

        page = context.new_page()
        all_posts = []
        seen_posts = set()
        review_status = "Pending"

        try:
            for keyword in keywords:

                print(f"\nSearching: {keyword}")

                search_url = (
                    "https://www.linkedin.com/search/results/content/"
                    f"?keywords={quote(keyword)}"
                    "&datePosted=%22past-24h%22"
                    "&sortBy=%22date_posted%22"
                    "&geoUrn=%5B%22103644278%22%5D"
                )

                page.goto(
                    search_url,
                    wait_until="domcontentloaded"
                )

                page.wait_for_timeout(5000)

                print("Keyword:", keyword)
                print("Title:", page.title())
                print("URL:", page.url)

                feed_labels = page.get_by_text("Feed post", exact=True)

                post_elements = feed_labels.locator("xpath=../..")

                posts = post_elements.all_inner_texts()

                print("\nPosts found:", len(posts))


                for index, post in enumerate(posts[:5], start=1):

                    post_key = post.strip().lower()

                    post_element = post_elements.nth(index - 1)

                    links = post_element.locator("a").evaluate_all(
                         "(elements) => elements.map(a => a.href)"
                    )

                    profile_url = next(
                        (
                            link for link in links
                            if "/in/" in link or "/company/" in link
                        ),
                        "Not Found"
                    )

                    print("Profile URL:", profile_url)

                    print("Links inside this post:", links)

                    timestamp_links = post_element.locator("a").evaluate_all("""
                    (elements) => elements
                        .filter(a => {
                            const text = a.innerText.trim();
                            return /^\\d+[mhdw]$/.test(text);
                        })
                        .map(a => ({
                            text: a.innerText.trim(),
                            url: a.href
                        }))
                    """)

                    print("Timestamp links:", timestamp_links)

                    post_html = post_element.evaluate("(el) => el.outerHTML")

                    data_attributes = post_element.evaluate("""
                    (el) => {
                        let result = [];
                        let elements = [el, ...el.querySelectorAll("*")];

                        for (let item of elements) {
                            for (let attr of item.attributes) {
                                if (attr.name.startsWith("data-")) {
                                   result.push({
                                       tag: item.tagName,
                                       name: attr.name,
                                       value: attr.value
                                   });
                               }
                           }
                       }

                       return result;
                    }
                    """)

                    print("Data attributes:", data_attributes)

                    attributes = post_element.evaluate("""
                    (el) => {
                        let result = [];
                        let elements = [el, ...el.querySelectorAll("*")];

                        for (let item of elements) {
                           for (let attr of item.attributes) {
                               if (
                                   attr.name.toLowerCase().includes("urn") ||
                                   attr.name.toLowerCase().includes("activity") ||
                                   attr.value.includes("activity")
                               ) {
                                   result.push({
                                       tag: item.tagName,
                                       attribute: attr.name,
                                       value: attr.value
                                    });
                                }
                            }
                        }

                        return result;
                    }
                    """)

                    print("Post identifier attributes:", attributes)


                    activity_ids = re.findall(
                        r"urn(?::|%3A)li(?::|%3A)activity(?::|%3A)(\d+)",
                        post_html,
                        re.IGNORECASE
                    )

                    print("Activity IDs found:", activity_ids)

                    post_url = "Not Found"


                    for link in links:

                        match = re.search(
                            r"highlightedUpdateUrn=urn%3Ali%3Aactivity%3A(\d+)",
                            link,
                            re.IGNORECASE
                     )

                    if match:
                        activity_id = match.group(1)

                        post_url = (
                         f"https://www.linkedin.com/feed/update/"
                         f"urn:li:activity:{activity_id}/"
                       )
                        break


                    if post_url == "Not Found":

                       match = re.search(
                       r"urn:li:activity:(\d+)",
                       post_html
                      )

                       if match:
                           activity_id = match.group(1)

                           post_url = (
                            f"https://www.linkedin.com/feed/update/"
                            f"urn:li:activity:{activity_id}/"
                        )

                    if post_key in seen_posts:
                         print("Duplicate post skipped.")
                         continue

                    seen_posts.add(post_key)

                    location_status = check_location(post)
                    relevance_status = check_job_relevance(post)
                    emails = extract_emails(post)
                    recruiter_name = extract_recruiter_name(post)

                    if location_status != "USA":
                       review_status = "Needs Location Review"
                    else:
                       review_status = "Pending"

                       

                    all_posts.append({
                        "keyword": keyword,
                        "location_status": location_status,
                        "relevance_status": relevance_status,
                        "emails": emails,
                        "recruiter_name": recruiter_name,
                        "post_url": post_url,
                        "profile_url": profile_url,
                        "review_status": review_status,
                        "post_text": post
                        
                    })

                    print(f"\n--- Post {index} ---")
                    print("Location Status:", location_status)
                    print("Job Relevance:", relevance_status)
                    print("Emails:", emails)
                    print("Recruiter Name:", recruiter_name)
                    print("Review Status:", review_status)
                    print("Post URL:", post_url)
                    print("Profile URL:", profile_url)

                    print(post[:1000])


                print("\nChecking page content...")

                main_text = page.locator("main").inner_text(
                    timeout=10000
                )

                print(main_text[:3000])

                feed_labels = page.get_by_text("Feed post", exact=True)

                print("\nFeed post labels found:", feed_labels.count())

                if feed_labels.count() > 0:

                    print("\nInspecting post containers:")

                    details = feed_labels.first.evaluate("""
                       (element) => {
                           let current = element;
                           let result = [];

                           for (let i = 0; i < 8 && current; i++) {
                              result.push({
                                  level: i,
                                  tag: current.tagName,
                                  className: current.className,
                                  text: current.innerText.substring(0, 300)
                                });

                                current = current.parentElement;
                            }

                            return result;
                        }
                    """)

                    for item in details:
                        print(item)

                print(f"\nPosts found: {len(posts)}")

                for index, post in enumerate(posts[:5], start=1):

                    location_status = check_location(post)

                    all_posts.append({
                        "keyword": keyword,
                        "location_status": location_status,
                        "post_text": post
                    })

                    print(f"\n--- Post {index} ---")
                    print("Location Status:", location_status)
                    print(post[:1000])

                choice = input(
                    "\nPress ENTER for next search or type 'q' to quit: "
                )

                if choice.lower() == "q":
                    break

        finally:

            with open(
                "posts_review.csv",
                "w",
                newline="",
                encoding="utf-8"
            ) as file:

                writer = csv.DictWriter(
                    file,
                    fieldnames=[
                        "keyword",
                        "recruiter_name",
                        "post_url",
                        "profile_url",
                        "location_status",
                        "relevance_status",
                        "emails",
                        "review_status",
                        "post_text"
                    ]
                )

                writer.writeheader()
                writer.writerows(all_posts)

            print(
                f"\nSaved {len(all_posts)} posts to posts_review.csv"
            )

            browser.close()


if __name__ == "__main__":
    search_linkedin()
