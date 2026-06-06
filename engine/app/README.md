# ENGINE CANASSON

## reload all data_test to refresh with new formula the ROI
$(for date_str in `ls data_test | grep .*2022$`; do python process_final_v0.1.py $date_str; done)

# USE CASE
OK the horse is NP -> https://www.pmu.fr/turf/22102022/r7/c5
OK the course never start -> https://www.pmu.fr/turf/02112022/r2/c5
OK rapport international -> https://www.pmu.fr/turf/09112022/r2/c3

## ISSUES
the newest prediction can failed (data_test + 1day ...)