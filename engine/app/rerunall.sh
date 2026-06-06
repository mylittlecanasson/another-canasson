
# working directory
cd ~/another-canasson/engine/app

# clear workspace
rm -f `find -name *.png`
rm -f `find -name response.json`

# rerun all
for date_str in `ls data_test | grep .*2022$`; do 
    python process_final_v0.1.py $date_str;
done

# compute winrate
python winrate_mylittlecanasson.py