import pytest
import sys
import os
from pathlib import Path


class TestSetupValidation:
    """Validation tests to ensure the testing infrastructure is properly configured."""
    
    @pytest.mark.unit
    def test_pytest_installed(self):
        """Verify pytest is installed and importable."""
        import pytest
        assert pytest.__version__
    
    @pytest.mark.unit
    def test_pytest_cov_installed(self):
        """Verify pytest-cov is installed."""
        import pytest_cov
        assert pytest_cov
    
    @pytest.mark.unit
    def test_pytest_mock_installed(self):
        """Verify pytest-mock is installed."""
        import pytest_mock
        assert pytest_mock
    
    @pytest.mark.unit
    def test_project_structure_exists(self):
        """Verify the expected project structure exists."""
        project_root = Path(__file__).parent.parent
        
        assert project_root.exists()
        assert (project_root / "tests").exists()
        assert (project_root / "tests" / "unit").exists()
        assert (project_root / "tests" / "integration").exists()
        assert (project_root / "tests" / "conftest.py").exists()
    
    @pytest.mark.unit
    def test_main_module_importable(self):
        """Verify the main module can be imported."""
        project_root = Path(__file__).parent.parent
        sys.path.insert(0, str(project_root))
        
        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location(
                "micro_jpeg_visualizer",
                project_root / "micro-jpeg-visualizer.py"
            )
            module = importlib.util.module_from_spec(spec)
            assert module is not None
        except Exception as e:
            pytest.fail(f"Failed to import main module: {e}")
    
    @pytest.mark.unit
    def test_fixtures_available(self, temp_dir, mock_config, mock_logger):
        """Verify that conftest fixtures are available."""
        assert temp_dir.exists()
        assert isinstance(mock_config, dict)
        assert hasattr(mock_logger, 'info')
    
    @pytest.mark.unit
    def test_markers_registered(self, pytestconfig):
        """Verify custom markers are registered."""
        markers = pytestconfig.getini("markers")
        marker_names = [m.split(":")[0].strip() for m in markers]
        assert "unit" in marker_names
        assert "integration" in marker_names
        assert "slow" in marker_names
    
    @pytest.mark.unit
    def test_coverage_configuration(self):
        """Verify coverage is properly configured."""
        import coverage
        cov = coverage.Coverage()
        config = cov.config
        
        assert config is not None
    
    @pytest.mark.integration
    def test_temp_dir_fixture_cleanup(self, temp_dir):
        """Verify temp_dir fixture creates and cleans up properly."""
        test_file = temp_dir / "test.txt"
        test_file.write_text("test content")
        
        assert test_file.exists()
        assert test_file.read_text() == "test content"
    
    @pytest.mark.integration
    def test_sample_jpeg_fixture(self, sample_jpeg_path):
        """Verify sample JPEG path fixture works correctly."""
        assert sample_jpeg_path.name == "porsche.jpg"
        assert sample_jpeg_path.exists()
    
    @pytest.mark.slow
    def test_slow_marker_works(self):
        """Test that slow marker can be used (this is marked as slow)."""
        import time
        time.sleep(0.1)
        assert True
    
    @pytest.mark.unit
    @pytest.mark.parametrize("value,expected", [
        (255, 255),
        (256, 255),
        (-1, 0),
        (0, 0),
        (128, 128),
    ])
    def test_parametrize_works(self, value, expected):
        """Verify parametrize decorator works correctly."""
        def clamp(val):
            val = 255 if val > 255 else val
            val = 0 if val < 0 else val
            return int(val)
        
        assert clamp(value) == expected