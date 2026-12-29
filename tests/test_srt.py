from search_videos.srt import Line, read_lines

# The first five cues of "Take Control of your Robot in Isaac Sim - Real2Sim Tutorial [VChG0cn05_0].en-orig.srt",
# byte for byte: YouTube's rolling auto-captions repeat each line and add 10 ms cues holding only the old line.
EXCERPT = (
    "1\n00:00:00,080 --> 00:00:01,670\n\r\nIn this tutorial, we will take a look at\n\n"
    "2\n00:00:01,670 --> 00:00:01,680\nIn this tutorial, we will take a look at\r\n \n\n"
    "3\n00:00:01,680 --> 00:00:04,230\nIn this tutorial, we will take a look at\r\nhow to control the S Soom 101 with a ROS\n\n"
    "4\n00:00:04,230 --> 00:00:04,240\nhow to control the S Soom 101 with a ROS\r\n \n\n"
    "5\n00:01:04,240 --> 00:01:05,990\nhow to control the S Soom 101 with a ROS\r\n2 joint state reader and then connect it\n\n"
)


def test_each_caption_line_appears_once_with_the_second_it_starts(tmp_path):
    path = tmp_path / "video.srt"
    path.write_bytes(EXCERPT.encode())

    assert read_lines(path) == [
        Line(start=0.08, text="In this tutorial, we will take a look at"),
        Line(start=1.68, text="how to control the S Soom 101 with a ROS"),
        Line(start=64.24, text="2 joint state reader and then connect it"),
    ]


def test_a_caption_repeated_later_in_the_video_is_kept(tmp_path):
    path = tmp_path / "video.srt"
    path.write_bytes((EXCERPT + "6\n00:01:06,000 --> 00:01:08,000\n2 joint state reader and then connect it\r\n"
                      "In this tutorial, we will take a look at\n\n").encode())

    assert read_lines(path)[-1] == Line(start=66.0, text="In this tutorial, we will take a look at")
