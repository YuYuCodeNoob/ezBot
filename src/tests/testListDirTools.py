import sys
from pathlib import Path
import asyncio
# 添加项目 src 目录到路径
src_dir = Path(__file__).parent.parent
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))
from tools.fileSystem import ListDirTool
def test_list_dir_tool():
    tool = ListDirTool()
    result = tool.execute(path='.')
    print(result)
test_list_dir_tool()