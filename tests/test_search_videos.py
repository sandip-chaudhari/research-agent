from search_videos import build_index, search_videos
from tests.fake_store import fake_store
from tests.test_srt import EXCERPT


def test_a_hit_names_the_video_and_gives_every_line_its_time_and_link(tmp_path):
    videos = tmp_path / "videos"
    videos.mkdir()
    (videos / "Take Control of your Robot in Isaac Sim - Real2Sim Tutorial [VChG0cn05_0].en-orig.srt").write_bytes(EXCERPT.encode())
    store = fake_store(tmp_path)
    build_index(store, str(videos))

    result = search_videos("joint state reader", store=store)

    assert "Video: Take Control of your Robot in Isaac Sim - Real2Sim Tutorial" in result
    assert "[00:00](https://youtu.be/VChG0cn05_0?t=0) In this tutorial, we will take a look at" in result
    assert "[00:01](https://youtu.be/VChG0cn05_0?t=1) how to control the S Soom 101 with a ROS" in result
    assert "[01:04](https://youtu.be/VChG0cn05_0?t=64) 2 joint state reader and then connect it" in result


def test_an_empty_index_says_nothing_was_found(tmp_path):
    assert search_videos("anything", store=fake_store(tmp_path)) == "No video moments found."
