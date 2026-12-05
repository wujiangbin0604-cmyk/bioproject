@echo off
setlocal
if not defined GENESCOPE_AGENT_PROVIDER if not defined GENESCOPE_AGENT_MODEL set GENESCOPE_AGENT_PROVIDER=adaptive
call "%~dp0start_local.cmd" %*
endlocal
