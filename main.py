from lab_sim import flu_season
import pandas as pd

years=int(input("How much flu seasons would you like to simulate: "))
# user defines number of flu seasons to be simulated.
# note: each yearly flu case profil is based on the same raw data of season 25/26; only the number of required yearly screens vary (assumption: Poisson distribution).

sim_data=pd.DataFrame()                 # dataframe to incorporate log events

for i in range(1,years+1):              # looping through each flu season and storing seasonal log events in dataframe
    protocol=flu_season(i)
    rows = []

    for exp_id, events in protocol.items():
        for event, time in events:
            rows.append({
                "exp_id": exp_id,
                "event": event,
                "time": time})

    df=pd.DataFrame(rows)
    sim_data=pd.concat([sim_data, df])

print(sim_data.head())
sim_data.to_csv("output/sim_data.csv")

# result: dataframe with log events including id's and timestamps
# next step -> table transformation, statistics on throughput times, identification of queues & bottlenecks, number of performed screens vs. required screens for each day
# distributions -> number of performed screens vs. required screens for each day -> coverage & cut-off
# alternate resource configurations