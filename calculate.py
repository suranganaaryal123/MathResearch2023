import numpy as np
import math
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans

#Read excel sheet and calculate product
data = pd.read_excel("PNUH_OGTT.xlsx")
data = data[['sigma','si']]
data['si'] = data['si'] * 6.944
data['mdi'] = data['si'] * data['sigma']
median = data['mdi'].median()
si = data['si']
sigma = data['sigma']
given = np.array(list(zip(data['si'], data['sigma'])))

#Function to Get Curve with 137 points
def fit_curve(median):
    input = 0.01
    x = []
    y = []
    for i in range(1000):
        x.append(input)
        output = median/input
        y.append(output)
        input = input + 0.01
    return x,y

calc_si,calc_sigma = fit_curve(median)
curve = pd.DataFrame()
curve['si_curve'] = calc_si
curve['sigma_curve'] = calc_sigma

#Method Get the Shortest Distance Btw Point and Curve
def min_distance_point(si,sigma):
    previous = float('inf')
    index = 0
    for i in range(1000):
        distance = math.dist([si,sigma],[calc_si[i],calc_sigma[i]])
        if distance < previous:
            previous = distance
            index = i
    return calc_si[index],calc_sigma[index],previous

new_si,new_sigma,new_distance = [],[],[]

#Iterate through the given data and calculate the distance between the given points and the curve
for row,x in enumerate(given):
    current_si, current_sigma, distance = min_distance_point(given[row][0],given[row][1])
    new_si.append(current_si)
    new_sigma.append(current_sigma)
    new_distance.append(distance)

#Save the points on curve and distance
data['si2'] = new_si
data['sigma2'] = new_sigma
data['distance'] = new_distance   # <<< FIXED

#Save the vector
def vector(si1,sigma1,si2,sigma2):
    x = si2-si1
    y = sigma2-sigma1
    return (x,y)

#Save the vectors
vectors = []
point1 = []
point2 = []
for i,x in enumerate(given):
    vector1 = vector(data['si'][i],data['sigma'][i],data['si2'][i],data['sigma2'][i])
    vectors.append(list(vector1))
    point1.append([data['si'][i],data['sigma'][i]])
    point2.append([data['si2'][i],data['sigma2'][i]])

#Save the points
data['si3'] = data['si2'] - data['si']
data['sigma3'] = data['sigma2'] - data['sigma']   # <<< FIXED (typo corrected)
data['ogpoint'] = point1
data['linepoint'] = point2
data['vectors'] = vectors

#Convert vectors into numeric columns for KMeans
# KMeans isn't able to take list or tuples which are the points. 
data['vec_x'] = data['si3']
data['vec_y'] = data['sigma3']
data['lp_x'] = data['si2']
data['lp_y'] = data['sigma2']
data['og_x'] = data['si']
data['og_y'] = data['sigma']

# K Means Clustering
kmeans = KMeans(n_clusters = 6)

#input = data[['distance','linepoint','mdi','vectors']]
input = data[['mdi','si','sigma','si2','sigma2','si3','sigma3','distance']]
kmeans.fit(input)

plt.scatter(si,sigma,c = kmeans.labels_)
plt.plot(calc_si,calc_sigma, color = 'r')
plt.ylim(0,3)
plt.xlabel("Insulin Sensitivity(SI)")
plt.ylabel("Beta-cell Function (Sigma)")
plt.show()

#Save CSV
data.to_csv("numbers.csv")
