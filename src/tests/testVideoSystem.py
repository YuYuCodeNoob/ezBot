import sys
from pathlib import Path
from string import Template
from ollama import Client
import platform
import json
src_dir = Path(__file__).parent.parent
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))
input_path = "/home/yyx/Desktop/MiniAgent/src/tests/testVd/test01.mp4"
output_path = "/home/yyx/Desktop/MiniAgent/src/tests/testVd/clipped_video.mp4"
from tools.videoSystem import VideoClipTool, VideoTranscribeTool
def test_video_clip_tool():
    tool = VideoClipTool()
    start_time = "10.1"
    end_time = "20.2"

    result = tool.execute(
        input_path=input_path,
        output_path=output_path,
        start_time=start_time,
        end_time=end_time
    )
    print(result)

def test_video_transcribe_tool():
    tool = VideoTranscribeTool()
    while True:
        result = tool.execute(input_path=input_path)
        if isinstance(result, str) and result.startswith("Error:"):
            continue
        else:
            for segment in result:
                print(f"[{segment['start_time']} - {segment['end_time']}] {segment['text']}")
            break
    print(result)
if __name__ == "__main__":
    test_video_clip_tool()
    test_video_transcribe_tool()