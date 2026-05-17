#step 0 : creating the bg

import numpy as np
import random
from dataclasses import dataclass #for not repeating code for dunder(double underscore methods)


#Parameters

I = 4   # number of inbound trucks
J = 4   # number of outbound trucks

L = 2   # number of inbound doors
M = 2   # number of outbound doors

UD = 1  # unloading/loading time per unit 

#all variables as per the paper




#Truck and Door Data




#sample array of trucks and their corresponding unloading/loading times at the doors
x = np.array([
    [5, 0, 2, 1],
    [1, 3, 0, 2],
    [0, 4, 6, 0],
    [2, 1, 3, 4]
]) 

y = (x > 0).astype(int) #converts the array to binary array, where 1 indicates a truck is assigned to a door and 0 indicates it is not


#inbound and outbound sequences of trucks

inbound_seq = [0, 1, 2, 3] #sequence of inbound trucks
outbound_seq = [0, 1, 2, 3] #sequence of outbound trucks

TT = np.array([
    [3, 5],
    [4, 2]
])

#this is the travel time matrix for the doors, where TT[i][j] represents the travel time from door i to door j

@dataclass
class TruckAssignment:
    truck_id: int
    door_id: int
    start_time: float
    finish_time: float

#this data structure gives us the cleanest way to represent the assignment of trucks to doors


def inbound_processing_time(truck_id, x, UD):

    total_units = np.sum(x[truck_id])

    return total_units * UD

#this gives us the total processing time for an inbound truck

def outbound_processing_time(truck_id, x, UD):

    total_units = np.sum(x[:, truck_id])

    return total_units * UD

#this gives us the total processing time for an outbound truck




#step 1: creating the inbound sequence
@dataclass
class InboundResult:
    truck_id: int
    door_id: int
    start_time: float
    finish_time: float

#this datclass is for scheduling the inbound trucks and doors

def schedule_inbound_trucks(inbound_seq, x, L, UD):

    # Time when each inbound door becomes free
    door_available_time = [0] * L

    results = []

    for truck_id in inbound_seq:

        # Select earliest available door
        door_id = int(np.argmin(door_available_time))

        # Truck starts when door is free
        start_time = int(door_available_time[door_id])

        # Processing duration
        processing_time = inbound_processing_time(
            truck_id,
            x,
            UD
        )

        # Finish unloading
        finish_time = int(start_time + processing_time)

        # Update door availability
        door_available_time[door_id] = finish_time

        # Store result
        results.append(
            InboundResult(
                truck_id=truck_id,
                door_id=door_id,
                start_time=start_time,
                finish_time=finish_time
            )
        )

    return results


inbound_results = schedule_inbound_trucks(
    inbound_seq,
    x,
    L,
    UD
)

#final inbound truck results with assigned doors and timings


@dataclass
class OutboundResult:
    truck_id: int
    door_id: int
    start_time: float
    finish_time: float



#outbound trucks class

def build_inbound_lookup(inbound_results):

    lookup = {}

    for r in inbound_results:
        lookup[r.truck_id] = r

    return lookup


#making a dictionary 

def compute_product_arrivals(
    x,
    inbound_lookup,
    outbound_door_id,
    TT
):

    arrivals = []

    I, J = x.shape

    for i in range(I):
        for j in range(J):

            # if products transferred
            if x[i][j] > 0:

                inbound_info = inbound_lookup[i]

            #lookups for the inbound truck's info from the dictionary

                inbound_finish = inbound_info.finish_time
                inbound_door = inbound_info.door_id

                #create variables for the inbound truck

                transfer_time = TT[inbound_door][outbound_door_id]

                #creating the transfer time matrix

                arrival_time = (inbound_finish + transfer_time)

                #total time required

                arrivals.append({
                    "inbound_truck": i,
                    "outbound_truck": j,
                    "units": x[i][j],
                    "arrival_time": arrival_time
                })


                #adding the arrival time of the products to the list of arrivals


    return arrivals


def schedule_outbound_trucks(
    outbound_seq,
    x,
    inbound_lookup,
    M,
    TT,
    UD
):

    # when outbound doors become free
    door_available_time = [0] * M

    results = []

    for truck_id in outbound_seq:

        # choose earliest available outbound door
        # FCFS outbound assignment logic
        door_id = int(np.argmin(door_available_time))

        # collect arrival times of all products
        # needed by this outbound truck
        product_arrivals = []

        I = x.shape[0]

        for i in range(I):

            units = x[i][truck_id]

            if units > 0:

                inbound_info = inbound_lookup[i]

                inbound_finish = inbound_info.finish_time
                inbound_door = inbound_info.door_id

                # transfer time from inbound door
                # to currently assigned outbound door
                transfer_time = TT[inbound_door][door_id]

                # products can move only after
                # full unloading of inbound truck
                arrival_time = (
                    inbound_finish
                    + transfer_time
                )

                product_arrivals.append(arrival_time)

        # latest product arrival
        # outbound truck must wait for ALL products
        latest_product_arrival = max(product_arrivals)

        # outbound truck starts loading when:
        # 1. door free
        # 2. all products available
        #
        # this implements:
        # max(FTOm, LTb)
        start_time = int(max(
            door_available_time[door_id],
            latest_product_arrival
        ))

        # total loading units
        total_units = np.sum(x[:, truck_id])

        # loading duration
        loading_time = total_units * UD

        # truck departure time
        finish_time = int(start_time + loading_time)

        # update door availability
        door_available_time[door_id] = finish_time

        results.append(
            OutboundResult(
                truck_id=truck_id,
                door_id=door_id,
                start_time=start_time,
                finish_time=finish_time
            )
        )

    return results


#computing the makespan of the outbound scheduling

def compute_makespan(outbound_results):

    finish_times = [
        r.finish_time
        for r in outbound_results
    ]

    return max(finish_times)


#evaluating the complete solution

def evaluate_solution(
    inbound_seq,
    outbound_seq,
    x,
    L,
    M,
    TT,
    UD
):

    # Phase 1 : inbound scheduling

    inbound_results = schedule_inbound_trucks(
        inbound_seq,
        x,
        L,
        UD
    )

    inbound_lookup = build_inbound_lookup(
        inbound_results
    )

    # Phase 2 : outbound scheduling

    outbound_results = schedule_outbound_trucks(
        outbound_seq,
        x,
        inbound_lookup,
        M,
        TT,
        UD
    )

    # Final objective function

    makespan = compute_makespan(
        outbound_results
    )

    return makespan


#now we have implemented the scheduling for both inbound and outbound trucks, but, the novelty of this paper is vns, so we need to implement that as well.
#new scheduling gives the door to first heavy duty work - to reduce bottleneck capacities and then the next heavy duty work and so on, but we can do better by using vns to explore the solution space and find better schedules.  

def generate_initial_sequences(x):

    I, J = x.shape

    # inbound priorities
    inbound_workload = []

    for i in range(I):

        total_units = np.sum(x[i])

        inbound_workload.append(
            (i, total_units)
        )

    # largest workload first
    inbound_workload.sort(
        key=lambda t: t[1],
        reverse=True
    )

    inbound_seq = [
        truck_id
        for truck_id, _
        in inbound_workload
    ]

    # outbound priorities
    outbound_workload = []

    for j in range(J):

        total_units = np.sum(x[:, j])

        outbound_workload.append(
            (j, total_units)
        )

    # largest workload first
    outbound_workload.sort(
        key=lambda t: t[1],
        reverse=True
    )

    outbound_seq = [
        truck_id
        for truck_id, _
        in outbound_workload
    ]

    return inbound_seq, outbound_seq
    

def pairwise_exchange(sequence):

    new_seq = sequence.copy()

    # choose 2 distinct positions
    i, j = random.sample(
        range(len(sequence)),
        2
    )

    # swap
    new_seq[i], new_seq[j] = (
        new_seq[j],
        new_seq[i]
    )

    return new_seq


#pairwise exchange swaps two trucks in the sequence

def single_insertion(sequence):

    new_seq = sequence.copy()

    # choose truck position
    remove_idx = random.randint(
        0,
        len(sequence)-1
    )

    # remove truck
    truck = new_seq.pop(remove_idx)

    # choose insertion position
    insert_idx = random.randint(
        0,
        len(sequence)-1
    )

    # insert truck
    new_seq.insert(insert_idx, truck)

    return new_seq


#single insertion removes one truck and inserts it somewhere else

def section_insertion(sequence):

    new_seq = sequence.copy()

    n = len(sequence)

    # choose section boundaries
    start = random.randint(0, n-2)
    end = random.randint(start+1, n-1)

    # extract section
    section = new_seq[start:end+1]

    # remove section
    del new_seq[start:end+1]

    # choose insertion point
    insert_idx = random.randint(
        0,
        len(new_seq)
    )

    # insert section
    for idx, val in enumerate(section):
        new_seq.insert(
            insert_idx + idx,
            val
        )

    return new_seq


#section insertion removes a block of trucks and inserts it elsewhere

def section_reverse(sequence):

    new_seq = sequence.copy()

    n = len(sequence)

    # choose boundaries
    start = random.randint(0, n-2)
    end = random.randint(start+1, n-1)

    # reverse selected section
    new_seq[start:end+1] = reversed(
        new_seq[start:end+1]
    )

    return new_seq


#section reverse reverses the order of trucks in a selected section


# TEMPERATURE PARAMETERS
#
# temperature controls probability
# of accepting worse solutions
#
# high temperature:
# more exploration
#
# low temperature:
# stricter optimization

INITIAL_TEMPERATURE = 100

COOLING_RATE = 0.95


#VNS + SA PERTURBATION

# 1. multiple neighborhoods
# 2. systematic neighborhood switching
# 3. probabilistic acceptance
# 4. temperature cooling


def variable_neighborhood_search(
    x,
    L,
    M,
    TT,
    UD,
    iterations=100
):

    # INITIAL SOLUTION GENERATION

    inbound_seq, outbound_seq = (
        generate_initial_sequences(x)
    )

    current_inbound = inbound_seq.copy()
    current_outbound = outbound_seq.copy()

    current_makespan = evaluate_solution(
        current_inbound,
        current_outbound,
        x,
        L,
        M,
        TT,
        UD
    )

    #best global solution found so far

    best_inbound = current_inbound.copy()
    best_outbound = current_outbound.copy()

    best_makespan = current_makespan

    print(
        "Initial makespan:",
        best_makespan
    )

    # NEIGHBORHOOD STRUCTURES

    operators = [

        pairwise_exchange,

        single_insertion,

        section_insertion,

        section_reverse
    ]

    #initial temperature

    temperature = INITIAL_TEMPERATURE

    # MAIN VNS LOOP

    for iteration in range(iterations):

        # SYSTEMATIC NEIGHBORHOOD SWITCHING


        for operator in operators:

            # generate neighboring solutions

            new_inbound = operator(
                current_inbound
            )

            new_outbound = operator(
                current_outbound
            )

            # evaluate new solution

            new_makespan = evaluate_solution(
                new_inbound,
                new_outbound,
                x,
                L,
                M,
                TT,
                UD
            )


            # DELTA CALCULATION
            # negative delta:
            # improvement
            
            # positive delta:
            # worse solution


            delta = (
                new_makespan
                - current_makespan
            )

            # ACCEPTANCE CRITERION

            accept = False

            # better solution always accepted

            if delta < 0:

                accept = True

            else:

                # SA STYLE PERTURBATION - sometimes accept worse solutions to escape local optima


                probability = np.exp(
                    -delta / temperature
                )

                random_value = random.random()

                if random_value < probability:

                    accept = True

            # UPDATE CURRENT SOLUTION

            if accept:

                current_inbound = (
                    new_inbound
                )

                current_outbound = (
                    new_outbound
                )

                current_makespan = (
                    new_makespan
                )

                # UPDATE GLOBAL BEST


                if current_makespan < best_makespan:

                    best_inbound = (
                        current_inbound.copy()
                    )

                    best_outbound = (
                        current_outbound.copy()
                    )

                    best_makespan = (
                        current_makespan
                    )

                    print(

                        f"Iteration {iteration} | "

                        f"Operator: "
                        f"{operator.__name__} | "

                        f"Improved makespan = "
                        f"{best_makespan}"
                    )


        # COOLING SCHEDULE-temperature gradually decreases
  

        temperature *= COOLING_RATE


    # FINAL BEST SOLUTION


    return (
        best_inbound,
        best_outbound,
        best_makespan
    )


#running the vns optimization

best_inbound, best_outbound, best_makespan = (
    variable_neighborhood_search(
        x,
        L,
        M,
        TT,
        UD,
        iterations=100
    )
)

print("\nFinal Best Solution")
print("-------------------")

print("Best inbound sequence:",best_inbound)

print("Best outbound sequence:",best_outbound)

print("Best makespan:",best_makespan)