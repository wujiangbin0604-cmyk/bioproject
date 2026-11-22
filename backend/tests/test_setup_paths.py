import pytest
from genescope import check_install_path


def test_short_windows_directory_installs_without_system_changes(tmp_path):
    check_install_path('D:/GeneScope/.venv-local', platform_name='nt', long_paths_enabled=False)


def test_deep_windows_directory_has_actionable_message_before_pip():
    with pytest.raises(RuntimeError,match='Windows安装路径过长'):
        check_install_path('D:/'+('nested/'*40)+'.venv-local',platform_name='nt',long_paths_enabled=False)


def test_explicit_windows_long_path_support_is_respected():
    check_install_path('D:/'+('nested/'*40)+'.venv-local',platform_name='nt',long_paths_enabled=True)


def test_non_windows_directories_are_not_restricted():
    check_install_path('/'+('nested/'*40)+'.venv-local',platform_name='posix',long_paths_enabled=False)
