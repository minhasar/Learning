from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score

X = [[500], [1000], [1500], [2000], [2500]]
y = [150, 200, 250, 300, 350]

model = LinearRegression()
model.fit(X, y)

y_pred = model.predict(X)
y_pred
#print(y_pred)

accuracy = r2_score(y, y_pred)
print("Model Accuracy :", accuracy) 

new_house=[[3000]]

predicted_price=model.predict(new_house)
print(predicted_price)

