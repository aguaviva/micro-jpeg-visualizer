import os
import sys
import tempfile
import shutil
from pathlib import Path
from typing import Generator, Any
from unittest.mock import Mock, MagicMock

import pytest

sys.path.insert(0, os.path.abspath(os.path.dirname(os.path.dirname(__file__))))


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Create a temporary directory for test files."""
    temp_path = Path(tempfile.mkdtemp())
    try:
        yield temp_path
    finally:
        if temp_path.exists():
            shutil.rmtree(temp_path)


@pytest.fixture
def temp_file(temp_dir: Path) -> Generator[Path, None, None]:
    """Create a temporary file for testing."""
    temp_file_path = temp_dir / "test_file.txt"
    temp_file_path.write_text("test content")
    yield temp_file_path


@pytest.fixture
def sample_jpeg_path() -> Path:
    """Return path to sample JPEG image."""
    return Path(__file__).parent.parent / "images" / "porsche.jpg"


@pytest.fixture
def mock_config() -> dict:
    """Return a mock configuration dictionary."""
    return {
        "debug": False,
        "verbose": True,
        "output_dir": "/tmp/output",
        "input_file": "test.jpg",
        "quality": 85,
    }


@pytest.fixture
def mock_logger() -> Mock:
    """Create a mock logger for testing."""
    logger = Mock()
    logger.debug = Mock()
    logger.info = Mock()
    logger.warning = Mock()
    logger.error = Mock()
    logger.critical = Mock()
    return logger


@pytest.fixture
def mock_file_system(monkeypatch) -> dict:
    """Mock file system operations."""
    mock_fs = {
        "open": Mock(),
        "exists": Mock(return_value=True),
        "isfile": Mock(return_value=True),
        "isdir": Mock(return_value=False),
        "makedirs": Mock(),
        "remove": Mock(),
    }
    
    for func_name, mock_func in mock_fs.items():
        if func_name == "open":
            monkeypatch.setattr("builtins.open", mock_func)
        else:
            monkeypatch.setattr(f"os.path.{func_name}", mock_func)
    
    return mock_fs


@pytest.fixture
def sample_binary_data() -> bytes:
    """Return sample binary data for testing."""
    return b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00'


@pytest.fixture
def mock_image_data() -> dict:
    """Return mock image data structure."""
    return {
        "width": 640,
        "height": 480,
        "format": "JPEG",
        "mode": "RGB",
        "data": bytearray(640 * 480 * 3),
    }


@pytest.fixture(autouse=True)
def reset_modules():
    """Reset imported modules between tests to avoid side effects."""
    modules_to_reset = [
        mod for mod in sys.modules.keys() 
        if mod.startswith("micro_jpeg") or mod == "micro-jpeg-visualizer"
    ]
    for mod in modules_to_reset:
        sys.modules.pop(mod, None)
    yield


@pytest.fixture
def captured_output(monkeypatch) -> dict:
    """Capture stdout and stderr for testing."""
    captured = {"stdout": [], "stderr": []}
    
    def mock_print(*args, **kwargs):
        output = " ".join(str(arg) for arg in args)
        captured["stdout"].append(output)
    
    monkeypatch.setattr("builtins.print", mock_print)
    return captured


@pytest.fixture
def mock_argv(monkeypatch) -> list:
    """Mock command line arguments."""
    default_argv = ["micro-jpeg-visualizer.py"]
    monkeypatch.setattr("sys.argv", default_argv)
    return default_argv


@pytest.fixture
def performance_timer():
    """Simple performance timer for tests."""
    import time
    
    class Timer:
        def __init__(self):
            self.start_time = None
            self.end_time = None
        
        def start(self):
            self.start_time = time.time()
        
        def stop(self):
            self.end_time = time.time()
        
        @property
        def elapsed(self):
            if self.start_time and self.end_time:
                return self.end_time - self.start_time
            return None
    
    return Timer()


@pytest.fixture
def zigzag_data() -> list:
    """Return the zigzag pattern used in JPEG encoding."""
    return [0,  1,  8, 16,  9,  2,  3, 10,
            17, 24, 32, 25, 18, 11,  4,  5,
            12, 19, 26, 33, 40, 48, 41, 34,
            27, 20, 13,  6,  7, 14, 21, 28,
            35, 42, 49, 56, 57, 50, 43, 36,
            29, 22, 15, 23, 30, 37, 44, 51,
            58, 59, 52, 45, 38, 31, 39, 46,
            53, 60, 61, 54, 47, 55, 62, 63]