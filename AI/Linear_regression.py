from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score

X = [[500], [1000], [1500], [2000], [2500]]
y = [15000, 20000, 25000, 30000, 35000]

model = LinearRegression()
model.fit(X, y)

y_pred = model.predict(X)

accuracy = r2_score(y, y_pred)
print("Model Accuracy :", accuracy) 

new_house=[[3000]]

predicted_price=model.predict(new_house)
print('predicted_price for',new_house,' sqft house is',predicted_price)

