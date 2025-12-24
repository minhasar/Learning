from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score

X = [[1], [2], [3], [4], [5],[6], [7], [8],[9],[10]]
y = [35, 40, 45, 50, 55,60,65,70,80,90]

model = LinearRegression()
model.fit(X, y)

y_pred = model.predict(X)

accuracy = r2_score(y, y_pred)
print("Model Accuracy :", accuracy) 

new_hours=[[11]]

predicted_marks=model.predict(new_hours)
print('Predicted marks for ',new_hours,'is',predicted_marks)

# when number of hours studies is proportional to the marks obtained
# x being number of hours
# y being marks obtained
