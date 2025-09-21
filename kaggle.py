import pandas as pd # data processing, CSV file I/O (e.g. pd.read_csv)
import pandas as pd
import warnings
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.metrics import accuracy_score
from sklearn.preprocessing import StandardScaler 
from sklearn.model_selection import train_test_split

main_df = pd.read_csv("water_potability.csv")
df = main_df.copy()
df.head()
warnings.filterwarnings('ignore')

df['ph'] = df['ph'].fillna(df['ph'].mean())
df['Sulfate'] = df['Sulfate'].fillna(df['Sulfate'].mean())
df['Trihalomethanes'] = df['Trihalomethanes'].fillna(df['Trihalomethanes'].mean())
X = df.drop('Potability', axis=1)
y = df['Potability']
scaler = StandardScaler()
X = scaler.fit_transform(X)

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.33, random_state=42)
from sklearn.ensemble import RandomForestClassifier
# Creating model object
model_rf = RandomForestClassifier(n_estimators=300,min_samples_leaf=0.16, random_state=42)
# Training Model
model_rf.fit(X_train, y_train)
# Making Prediction
pred_rf = model_rf.predict(X_test)
# Calculating Accuracy Score
rf = accuracy_score(y_test, pred_rf)
print(classification_report(y_test,pred_rf))
# confusion Maxtrix
cm3 = confusion_matrix(y_test, pred_rf)
import joblib
joblib.dump(model_rf, "random_forest_model.pkl")

