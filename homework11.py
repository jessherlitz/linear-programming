## Homework 11

## Question 15.2.1

import pandas as pd
from pulp import *

df = pd.read_excel('diet.xls')
# print(df.shape)
# print(df.columns)
# print(df.head())
# print(df.tail())

food_df = df.iloc[:64]
foods = []

for food_name in food_df['Foods']:
	foods.append(food_name)
#print(foods)

cost = {}
for _, row in food_df.iterrows():
	cost[row['Foods']] = row['Price/ Serving']
#print(cost)

nutrient_cols = list(df.columns[3:])
# print(nutrient_cols)

data = {}
for _, row in food_df.iterrows():
	data[row['Foods']] = {}
	for n in nutrient_cols:
		data[row['Foods']][n] = row[n]
#print(data)

min_val = {}
max_val = {}
for n in nutrient_cols:
	min_val[n] = df.iloc[65][n]
	max_val[n] = df.iloc[66][n]
# print(min_val)
# print(max_val)

problem = LpProblem("DietHomework", LpMinimize)

x = {}
for f in foods:
	x[f] = LpVariable(f, lowBound=0)

total_cost = []
for f in foods:
	total_cost.append(cost[f] * x[f])
problem += lpSum(total_cost)

for n in nutrient_cols:
	nutrient_total = []
	for f in foods:
		nutrient_total.append(data[f][n] * x[f])
	problem += lpSum(nutrient_total) >= min_val[n]
	problem += lpSum(nutrient_total) <= max_val[n]

problem.solve(PULP_CBC_CMD(msg=0))
print("\nStatus:", LpStatus[problem.status])

for f in foods:
	if x[f].varValue > 0:
		print(f"{f}: {x[f].varValue:.4f}")

print(f"\n\nTotal cost: ${value(problem.objective):.4f}\n\n")


## Question 15.2.2

problem2 = LpProblem("DietHomeworkPart2", LpMinimize)

x2 = {}
for f in foods:
	x2[f] = LpVariable(f + "-part2", lowBound=0)

y = {}
for f in foods:
	y[f] = LpVariable(f + "-selected", cat="Binary")

M = 10000
total_cost2 = []
for f in foods:
	problem2 += x2[f] <= M * y[f]
	problem2 += x2[f] >= 0.1 * y[f]
	total_cost2.append(cost[f] * x2[f])
problem2 += lpSum(total_cost2)

for n in nutrient_cols:
	nutrient_total2 = []
	for f in foods:
		nutrient_total2.append(data[f][n] * x2[f])
	problem2 += lpSum(nutrient_total2) >= min_val[n]
	problem2 += lpSum(nutrient_total2) <= max_val[n]

# at most one of celery/broccoli
problem2 += y['Celery, Raw'] + y['Frozen Broccoli'] <= 1

# at least 3 meats
meats = [
    'Roasted Chicken',
    'Poached Eggs',
    'Scrambled Eggs',
    'Bologna,Turkey',
    'Frankfurter, Beef',
    'Ham,Sliced,Extralean',
    'Kielbasa,Prk',
    'Pork',
    'Sardines in Oil',
    'White Tuna in Water'
]

meat_total = []
for f in meats:
    meat_total.append(y[f])
problem2 += lpSum(meat_total) >= 3

# only choose 1 type of egg
#problem2 += y['Poached Eggs'] + y['Scrambled Eggs'] <= 1

problem2.solve(PULP_CBC_CMD(msg=0))
print("\nStatus:", LpStatus[problem2.status])

for f in foods:
	if x2[f].varValue > 0:
		print(f"{f}: {x2[f].varValue:.4f}")

print(f"\n\nTotal cost: ${value(problem2.objective):.4f}\n\n")

