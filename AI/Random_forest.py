# ecample of pd and loan eligibility 
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

data = {"income":[15000,12000,25000,5000,300000,10000,22000,8000],
        "credit_score":[720,650,800,550,760,600,700,500],
        "loan_amount":[5000,40000,6000,25000,12000,30000,90000,200000],
        "eligible":[1,1,1,0,1,0,1,0]
       }

data

df=pd.DataFrame(data)
df

X=df[["income","credit_score","loan_amount"]]
y= df["eligible"]

X_train,X_test, y_train,y_test =train_test_split(X,y,test_size=0.25,random_state=42)

model = RandomForestClassifier()
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
print("Predictions:", y_pred)

accuracy = accuracy_score(y_test, y_pred)
print("Model Accuracy:", accuracy)

new_income = 20000
new_credit_score = 710
new_load_amount = 70000 

y_pred = model.predict([[new_income,new_credit_score,new_load_amount]])
print("Predictions:", y_pred)

print("Predicted Value:", y_pred[0])

print ("eligible" if y_pred[0]==1 else "not Eligible")
 
