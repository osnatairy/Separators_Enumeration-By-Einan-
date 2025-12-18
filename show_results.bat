@echo off
set start_time=%time%

call venv\Scripts\activate

python show_results.py

set end_time=%time%
REM Calculate the elapsed time in seconds
REM Note: Batch script does not have built-in time difference calculation
echo Start time: %start_time%
echo End time: %end_time%