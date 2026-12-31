"""Which of a week's stories to tell in full, on the page and in the email."""

from collections import Counter

# A briefing is read in about five minutes. The rest of the week's stories follow as headlines.
IN_FULL = 8
FROM_ONE_REGION = 2


def spread_out(stories) -> list:
    """The week's stories to tell in full, newest first: a turn for each region, then a second."""
    chosen, used = [], Counter()
    for turn in range(1, FROM_ONE_REGION + 1):
        for story in stories:
            regions = {country.region_id for country in story.countries.all()}
            if story in chosen or len(chosen) == IN_FULL:
                continue
            if all(used[region] < turn for region in regions):
                chosen.append(story)
                used.update(regions)
    return chosen
