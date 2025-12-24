# ecample of fraud check
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score


data = {"Amount":[2000,150,800,100,9500,300],
        "CountryRisk":[1,0,0,0,1,0],
        "PreviousFraudHistory":[1,0,1,0,1,0],
        "TransactiontimeNight":[1,0,1,1,1,0],
        "Fraud":[1,0,1,0,1,0]
       }

data

df=pd.DataFrame(data)
df

X=df[["Amount","CountryRisk","PreviousFraudHistory","TransactiontimeNight"]]
y= df["Fraud"]

X_train,X_test, y_train,y_test =train_test_split(X,y,test_size=0.25,random_state=42)

model = LogisticRegression()
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
print("Predictions:", y_pred)

accuracy = accuracy_score(y_test, y_pred)
print("Model Accuracy:", accuracy)

new_Amount =5000
new_CountryRisk=1
new_PreviousFraudHistory=0
new_TransactiontimeNight=1

y_pred = model.predict([[new_Amount,new_CountryRisk,new_PreviousFraudHistory,new_TransactiontimeNight]])
print("Predictions:", y_pred)

print("Predicted Value:", y_pred[0])

print ("Fraud" if y_pred[0]==1 else "Not Fraud")
 

