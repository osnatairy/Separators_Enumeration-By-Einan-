@echo off
setlocal EnableDelayedExpansion
set start_time=%time%

call venv\Scripts\activate

REM Loop through the parameters and execute the Python script
for /L %%i in (1,1,100) do (
    echo Running script with parameter: %%i
    python run_script.py %%i
    
    REM Capture the exit code of the Python script
    set exit_code=!errorlevel!
    echo Exit code: !exit_code!
    echo -------------------------
)

set end_time=%time%
REM Calculate the elapsed time in seconds
REM Note: Batch script does not have built-in time difference calculation
echo Start time: %start_time%
echo End time: %end_time%