import logging.config

from epidemic_sim import EpidemicTestSimulator
import simpy, logging

logging.basicConfig(level=logging.INFO, format="%(levelname)s - %(message)s")


def screening(env, num_screenings, pcr_mach, pcr_reag, prep_reag, gel_stat, sequ_mach, tech, log, day, visual_number):

    """Looping through each experiment and enabling parallelism [no "yield env.process(experiment_run)"]."""

    for screen in range(1,num_screenings+1):

        exp_id = f"{visual_number}_{day}_{screen}"

        experiment_run=experiment(env, pcr_mach, pcr_reag, prep_reag, gel_stat, sequ_mach, tech, log, exp_id)
        env.process(experiment_run)

        logging.info(f"Experiment {screen} successfully created.")

        yield env.timeout(10)           # heuristic: experiment request pops in each 10 min


def experiment(env, pcr_mach, pcr_reag, prep_reag, gel_stat, sequ_mach, tech, dic, name):

    """lab SOP: specimen preparation -> pcr -> gel electrophoresis -> sequencing -> typing (sequence analysis)."""

    yield env.process(sample_prep(env, tech, prep_reag, pcr_reag, dic, name))
    yield env.process(pcr_run(env, pcr_mach, tech, dic, name))
    yield env.process(gel(env, gel_stat, tech, dic, name))
    yield env.process(sequ(env, tech, sequ_mach, dic, name))
    yield env.process(s_analysis(env, tech, dic, name))


def sample_prep(env, tech, prep_reag, pcr_reag, dic, name):

    """Sample preparation: technician request, use of reagents from container, simulation of working steps, event log."""

    with tech.request() as tc:
        log_event(dic, name, "wait_techn", env.now)
        yield tc
        log_event(dic, name, "start_exp", env.now)
        print(f"Experiment {name}: technician available; experiment can start.")
        yield env.timeout(1)

        with prep_reag.get(5) as prr:
            log_event(dic, name, "wait_prep_reag", env.now)
            yield prr
            log_event(dic, name, "start_sample_prep", env.now)
            print(f"Experiment {name}: sample gets prepared for assay.", env.now)
            yield env.timeout(15)
        log_event(dic, name, "finished_sample_prep", env.now)

        with pcr_reag.get(2) as pcr:
            log_event(dic, name, "wait_pcr_reag", env.now)
            yield pcr
            log_event(dic, name, "start_pcr_prep", env.now)
            print(f"Experiment {name}: PCR gets prepared for assay.", env.now)
            yield env.timeout(20)
        log_event(dic, name, "finished_pcr_prep", env.now)
    yield env.timeout(10)
    print(f"Experiment {name}: Technician finished sample prep.", env.now)

def pcr_run(env, pcr_mach, tech, dic, name):

    """PCR machine request, technician request, loading and running PCR, event log."""

    with pcr_mach.request() as pcm:
        log_event(dic, name, "wait_pcr", env.now)
        yield pcm
        log_event(dic, name, "setup_pcr", env.now)

        with tech.request() as tc2:
            log_event(dic, name, "wait_techn", env.now)
            yield tc2
            log_event(dic, name, "start_pcr_load", env.now)
            print(f"Experiment {name}: PCR gets loaded with sample.", env.now)
            yield env.timeout(5)

        log_event(dic, name, "start_PCR", env.now)
        print(f"Experiment {name}: PCR is running.", env.now)
        yield env.timeout(90)

    log_event(dic, name, "finished_PCR", env.now)
    print(f"Experiment {name}: PCR run finished.", env.now)

def gel(env, gel_stat, tech, dic, name):

    """Gel station request, technician request, loading and running gel, event log."""

    with gel_stat.request() as gs:
        log_event(dic, name, "wait_gel_station", env.now)
        yield gs
        log_event(dic, name, "setup_gel_station", env.now)

        with tech.request() as tc3:
            log_event(dic, name, "wait_techn", env.now)
            yield tc3
            log_event(dic, name, "start_gel_load", env.now)
            print(f"Experiment {name}: Gel gets loaded with sample.", env.now)
            yield env.timeout(10)

        log_event(dic, name, "start_gel_run", env.now)
        print(f"Experiment {name}: Gel is running.", env.now)
        yield env.timeout(40)

    log_event(dic, name, "finished_gel_run", env.now)
    print(f"Experiment {name}: Gel run finished.", env.now)


def sequ(env, tech, sequ_mach, dic, name):

    """Technician request, sequencing machine request, perform sequencing, event log."""

    with tech.request() as tc4:
        log_event(dic,name, "wait_techn", env.now)
        yield tc4
        log_event(dic, name, "prep_sequ", env.now)
        print(f"Experiment {name}: Sample gets prepared for sequencing.", env.now)

        with sequ_mach.request() as sm:
            log_event(dic, name, "wait_sequ", env.now)
            yield sm
            log_event(dic, name, "start_sequ", env.now)
            print(f"Experiment {name}: Sample gets sequenced.", env.now)
            yield env.timeout(90)

        log_event(dic, name, "finished_sequ", env.now)


def s_analysis(env, tech, dic, name):

    """Technician request, final data analysis."""

    with tech.request() as tc5:
        log_event(dic, name, "wait_techn", env.now)
        yield tc5
        log_event(dic, name, "start_typing", env.now)
        print(f"Experiment {name}: Sample gets typed.", env.now)
        yield env.timeout(15)

    log_event(dic, name, "finished_exp", env.now)
    print(f"Experiment {name}: Sample successfully typed; experiment finished.", env.now)


def stock_up(env, reagent, dic, day, visual_number):

    """Stocking up process."""

    log_event(dic, "stock", f"refilling_stock_day_{day}_season_{visual_number}", env.now)
    yield env.timeout(40)
    vol_to_refill = reagent.capacity - reagent.level
    yield reagent.put(vol_to_refill)
    yield env.timeout(2)
    log_event(dic, "stock", f"refilled_stock_day_{day}_season_{visual_number}", env.now)
    logging.info("Stock successfully refilled.")


def stock_check(env, pcr_reag, prep_reag, dic, day, visual_number):

    """Checking reagent stocks, and initializing stocking up process if required."""

    log_event(dic, "stock", f"check_stock_day_{day}_season_{visual_number}", env.now)
    if pcr_reag.level < 5:
        yield env.process(stock_up(env,pcr_reag, dic, day, visual_number))
    if prep_reag.level < 5:
        yield env.process(stock_up(env,prep_reag, dic, day, visual_number))
    yield env.timeout(60)
    logging.info("Stock successfully checked.")


def season(env, daily_screens, pcr_mach, pcr_reag, prep_reag, gel_stat, sequ_mach, tech, log, visual_number):

    """Looping through each day and fetching required amount of screens for each day, as well as defining
    the two main operating processes: lab operation procedure and stock monitoring."""

    day = 0
    for daily_screen in daily_screens:
        day += 1
        logging.info(f"Day {day} in season {visual_number} successfully created.")

        env.process(screening(env, daily_screen, pcr_mach, pcr_reag, prep_reag,
                              gel_stat, sequ_mach, tech, log, day, visual_number))

        env.process(stock_check(env, pcr_reag, prep_reag, log, day, visual_number))

        yield env.timeout(8*60)


def log_event(log, exp_id, event, time):

    """Dictionary definition for logging events."""

    log.setdefault(exp_id, []).append((event, time))


def flu_season(visual_number):          # visual number refers to the number of separate flu seasons as determined in epidemic_sim.py

    """Setting up lab simulation environment, loading array of daily screens (consecutive for the entire flu season),
    event log dictionary, defining lab resources, main process and total screening time horizon (8 hours * 60 min * length of flu season in days)."""

    env=simpy.Environment()

    epi=EpidemicTestSimulator()
    daily_screens=epi.simulate()
    epi.visualize(visual_number)
    logging.info("Successfully created screening series over entire flu season.")

    log = {}                                                # event log dictionary for later data analysis

    # MAIN RESOURCES
    pcr_mach=simpy.Resource(env,capacity=2)                 # PCR machines
    pcr_reag=simpy.Container(env,100, init=100)     # PCR reagents
    prep_reag=simpy.Container(env, 100, init=100)   # specimen preparation reagent
    gel_stat=simpy.Resource(env,capacity=2)                 # gel electrophoresis stations
    sequ_mach=simpy.Resource(env, capacity=1)               # sequencing machines
    tech=simpy.Resource(env, capacity=2)                    # lab technicians

    env.process(season(env, daily_screens, pcr_mach, pcr_reag, prep_reag,
                       gel_stat, sequ_mach, tech, log, visual_number))

    env.run(until=8 * 60 * len(daily_screens))

    return log