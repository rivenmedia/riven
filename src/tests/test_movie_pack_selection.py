from types import SimpleNamespace

from program.services.downloaders import pick_movie_file


def _file(
    filename: str,
    filesize: int,
    download_url: str | None = "https://example.test/file",
):
    return SimpleNamespace(
        filename=filename,
        filesize=filesize,
        download_url=download_url,
    )


def test_multi_movie_pack_selects_matching_year():
    files = [
        _file("The.Fast.and.the.Furious.2001.2160p.UHD.BluRay.mkv", 20_000_000_000),
        _file("2.Fast.2.Furious.2003.2160p.UHD.BluRay.mkv", 22_000_000_000),
        _file("Fast.X.2023.2160p.UHD.BluRay.mkv", 25_000_000_000),
    ]

    picked = pick_movie_file(files, 2003, "2 Fast 2 Furious")

    assert picked is not None
    assert picked[0].filename == "2.Fast.2.Furious.2003.2160p.UHD.BluRay.mkv"


def test_multi_movie_pack_without_matching_year_returns_none():
    files = [
        _file("The.Fast.and.the.Furious.2001.2160p.UHD.BluRay.mkv", 20_000_000_000),
        _file("Fast.X.2023.2160p.UHD.BluRay.mkv", 25_000_000_000),
    ]

    assert pick_movie_file(files, 2003, "2 Fast 2 Furious") is None


def test_movie_with_extra_selects_main_feature():
    files = [
        _file("Psycho.1960.1080p.BluRay.mkv", 18_000_000_000),
        _file("Partners.In.Crime.1080p.BluRay.mkv", 1_200_000_000),
    ]

    picked = pick_movie_file(files, 1960, "Psycho")

    assert picked is not None
    assert picked[0].filename == "Psycho.1960.1080p.BluRay.mkv"


def test_undated_candidates_fall_back_to_title_match():
    files = [
        _file("Alpha.Movie.1080p.BluRay.mkv", 10_000_000_000),
        _file("Beta.Movie.1080p.BluRay.mkv", 12_000_000_000),
    ]

    picked = pick_movie_file(files, None, "Alpha Movie")

    assert picked is not None
    assert picked[0].filename == "Alpha.Movie.1080p.BluRay.mkv"


def test_same_year_candidates_prefer_matching_title():
    files = [
        _file("Alpha.Movie.2020.1080p.BluRay.mkv", 10_000_000_000),
        _file("Beta.Movie.2020.1080p.BluRay.mkv", 12_000_000_000),
    ]

    picked = pick_movie_file(files, 2020, "Alpha Movie")

    assert picked is not None
    assert picked[0].filename == "Alpha.Movie.2020.1080p.BluRay.mkv"


def test_same_year_candidates_without_title_match_prefer_largest_file():
    files = [
        _file("Some.Movie.2020.1080p.BluRay.mkv", 15_000_000_000),
        _file("Some.Movie.Bonus.2020.1080p.BluRay.mkv", 900_000_000),
    ]

    picked = pick_movie_file(files, 2020, "Localized Title")

    assert picked is not None
    assert picked[0].filename == "Some.Movie.2020.1080p.BluRay.mkv"


def test_adjacent_year_with_matching_title_is_accepted():
    files = [
        _file("Alpha.Movie.2019.1080p.BluRay.mkv", 10_000_000_000),
        _file("Alpha.Movie.2019.2160p.UHD.BluRay.mkv", 20_000_000_000),
    ]

    picked = pick_movie_file(files, 2020, "Alpha Movie")

    assert picked is not None
    assert picked[0].filename == "Alpha.Movie.2019.2160p.UHD.BluRay.mkv"


def test_adjacent_year_with_different_title_is_rejected():
    files = [
        _file("Other.Movie.2019.1080p.BluRay.mkv", 10_000_000_000),
        _file("Another.Movie.2021.1080p.BluRay.mkv", 12_000_000_000),
    ]

    assert pick_movie_file(files, 2020, "Alpha Movie") is None


def test_missing_requested_year_uses_title_match_on_dated_candidates():
    files = [
        _file("Alpha.Movie.2020.1080p.BluRay.mkv", 10_000_000_000),
        _file("Alpha.Movie.2020.2160p.UHD.BluRay.mkv", 20_000_000_000),
        _file("Beta.Movie.2021.2160p.UHD.BluRay.mkv", 25_000_000_000),
    ]

    picked = pick_movie_file(files, None, "Alpha Movie")

    assert picked is not None
    assert picked[0].filename == "Alpha.Movie.2020.2160p.UHD.BluRay.mkv"


def test_larger_matching_file_without_download_url_is_skipped():
    files = [
        _file(
            "Alpha.Movie.2020.2160p.UHD.BluRay.mkv",
            20_000_000_000,
            download_url=None,
        ),
        _file("Alpha.Movie.2020.1080p.BluRay.mkv", 10_000_000_000),
    ]

    picked = pick_movie_file(files, 2020, "Alpha Movie")

    assert picked is not None
    assert picked[0].filename == "Alpha.Movie.2020.1080p.BluRay.mkv"


def test_only_matching_file_without_download_url_returns_none():
    files = [
        _file(
            "Alpha.Movie.2020.1080p.BluRay.mkv",
            10_000_000_000,
            download_url="",
        ),
        _file("Beta.Movie.2023.1080p.BluRay.mkv", 12_000_000_000),
    ]

    assert pick_movie_file(files, 2020, "Alpha Movie") is None


def test_mixed_dated_and_undated_keeps_title_matching_undated_file():
    files = [
        _file("Other.Movie.2010.1080p.BluRay.mkv", 12_000_000_000),
        _file("Alpha.Movie.1080p.BluRay.mkv", 10_000_000_000),
    ]

    picked = pick_movie_file(files, 2020, "Alpha Movie")

    assert picked is not None
    assert picked[0].filename == "Alpha.Movie.1080p.BluRay.mkv"


def test_mixed_dated_and_undated_without_download_url_returns_none():
    files = [
        _file("Other.Movie.2010.1080p.BluRay.mkv", 12_000_000_000),
        _file("Alpha.Movie.1080p.BluRay.mkv", 10_000_000_000, download_url=None),
    ]

    assert pick_movie_file(files, 2020, "Alpha Movie") is None


def test_single_movie_file_is_returned():
    files = [_file("Inception.2010.1080p.BluRay.mkv", 14_000_000_000)]

    picked = pick_movie_file(files, 2010, "Inception")

    assert picked is not None
    assert picked[0].filename == "Inception.2010.1080p.BluRay.mkv"


def test_empty_file_list_returns_none():
    assert pick_movie_file([], 2010, "Inception") is None
