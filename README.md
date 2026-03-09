
# 🧪 Flu Season Laboratory Simulation

A discrete-event simulation of a molecular diagnostics lab during flu seasons.  


----------
## 🧠 Concept Overview

### 1️⃣ Epidemic Model

-   Weekly flu incidence data is converted to daily cases.
    
-   A scaling factor estimates how many cases require genotyping (for severe and local cases).
    
-   Daily screening demand is sampled using a Poisson distribution.
    

### 2️⃣ Lab Workflow (per experiment)

Each screening goes through a standard operating procedure:

```
→ Sample Preparation
→ PCR
→ Gel Electrophoresis
→ Sequencing
→ Sequence Analysis (Genotyping)
→ Data Analysis
```

### 3️⃣ Parallel Simulation

-   Multiple experiments run concurrently.
    
-   Limited resources create waiting times.
    
-   Reagents are consumed and automatically refilled when low.
    

### 4️⃣ Outputs

-   Event log with timestamps converted into a dataframe and locally stored as ```.csv``` file
-   For each flu season a visualization with incidences, actual required screens and lambda as expectation value is created.

    

----------

## 📁 Project Structure

```
main.py
epidemic_sim.py
lab_sim.py
flu_data.csv
```

### `main.py`

-   Entry point
    
-   Runs multiple simulated flu seasons
    
-   Aggregates event logs into a DataFrame
    
-   Exports results as CSV
    

### `epidemic_sim.py`

Handles epidemiological data:

-   Loads flu incidence data
    
-   Validates & cleans dataset
    
-   Converts weekly → daily cases
    
-   Simulates required daily screenings
    
-   Generates visualizations
    

### `lab_sim.py`

SimPy-based lab simulation:

-   Defines lab resources
    
-   Implements lab workflow
    
-   Handles parallel experiments
    
-   Monitors and refills reagent stock
    
-   Logs all events
    
### `flu_data.csv`

Data obtained from AGES: https://www.ages.at/mensch/krankheit/krankheitserreger-von-a-bis-z/grippe
(March 2026)
- Note: numbers indicate incidence per 100k; for the purpose of this training setup, numbers were adopted as absolute values.
----------

## ⚙️ Installation



### Install dependencies

```
pip install simpy numpy pandas matplotlib seaborn
```

----------

## ▶️ Usage

- Create an output folder in the current working directory: ``output/``

- Run the simulation:

```
python main.py
```

- You will be prompted at launch time:

```
How much flu seasons would you like to simulate:
```

----------

## 📊 Outputs

### 1. Event log CSV

```
output/sim_data.csv
```

contains:

exp_id  | event | time
    

----------

### 2. Demand & screening plots

```
output/season_plot_<n>.png
```

Shows:

-   Average daily flu cases
    
-   Required screenings (Poisson sampled)
    
-   Lambda (expected screenings)
    

----------

## 🧪 Lab Resources

| Resource                    | Type | Capacity |
|:----------------------------|:------:|------:|
| PCR machines                | Resource      | 2     |
| Gel stations                | Resource      | 2     |
| Sequencing machines         | Resource      | 1     |
| Lab technicians             | Resource      | 2     |
| PCR reagents                | Container      | 100 units     |
| Sample preparation reagents | Container      | 100 units    |


----------

## 🧬 Simulation Details

### Assumptions

-   All seasons use the same incidence pattern
    
-   Only demanded screens vary (Poisson randomness)
    
-   Constant lab operating hours

### Time Model

-   Unit: minutes
    
-   Lab day: 8 hours
    
-   Experiments arrive every 10 minutes (heuristic)
    

### Reagent Logic

-   Reagents consumed during preparation steps
    
-   Automatic stock check runs at least daily
    
-   Refilling triggered below threshold

### Process Logic  
```
flu_season
   ↓
season (loops through days)
   ├── screening (each day parallel experiments)
   │       └── experiment 1
   │       │       └── sample preparation
   │       │       └── pcr run
   │       │       └── gel run
   │       │       └── sequencing
   │       │       └── data analysis (geno-typing)
   │       └── experiment 2
   │       └── ...
   │
   └── stock_check (parallel to screening)
           └── stock_up (conditional)
```
### Function calling shema
```
+------------------+
|   flu_season()   |
+---------+--------+
          |
          v
+------------------+
|     season()     |
+----+---------+---+
     |         |
     v         v
+-----------+   +----------------+
|screening()|   |  stock_check() |
+----+------+   +--------+-------+
     |                   |
     v                   v
+----------------+   +----------------------+
| create exp #1  |   | check PCR reagents   |
| create exp #2  |   | check prep reagents  |
| ...            |   | if low → stock_up()  |
+-------+--------+   +----------+-----------+
        |                       |
        v                       v
+------------------------------------------+
|               experiment()               |
+--------------------+---------------------+
                     |
                     v
     +-------------------------------+
     |         sample_prep()         |
     +---------------+---------------+
                     |
                     v
     +-------------------------------+
     |           pcr_run()           |
     +---------------+---------------+
                     |
                     v
     +-------------------------------+
     |             gel()             |
     +---------------+---------------+
                     |
                     v
     +-------------------------------+
     |            sequ()             |
     +---------------+---------------+
                     |
                     v
     +-------------------------------+
     |         s_analysis()          |
     +-------------------------------+
```
----------

## 📈 Next Analysis Steps

Planned post-processing:

-   Transform event log dataframe into process table
    
-   Throughput time statistics
    
-   Queues and bottleneck identification

-   Number of performed screens vs. required screens for each day
       
-   Scenario testing with alternating resource configurations

----------

## 📖 License

This project is licensed under MIT License. See `LICENSE.md`  
You are free to use, modify, and distribute this code for personal or commercial purposes, provided that the original copyright and license notice are retained.



