
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

X = [[18], [22], [25], [28], [32], [38], [45], [50], [55], [60]]
y = [0, 0, 0, 0, 1, 1, 1, 1, 1, 1]

model = LogisticRegression()
model.fit(X, y)

y_pred = model.predict(X)
print("Predictions:", y_pred)

accuracy = accuracy_score(y, y_pred)
print("Model Accuracy:", accuracy)

new_age = [[60]]
predicted_val = model.predict(new_age)
print("Predicted Value:", predicted_val[0])
 
print ("eligible" if predicted_val[0]==1 else "not Eligible")



