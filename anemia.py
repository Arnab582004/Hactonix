import numpy as numpy
import pandas as pandas
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
from sklearn.utils import shuffle

df = pandas.read_excel(r"C:\Users\Arnab\OneDrive\Desktop\code\pythonprojects\Hacktonix\data\outputnew_expanded.xlsx")

print(df.head())
print(df.info())
print(df.describe())

print(df.isnull().sum())

# Clean up possible whitespace in headers/values and choose the right target column.
df.columns = df.columns.str.strip()
for col in ['Sex', 'Anaemic', 'Result']:
	if col in df.columns and df[col].dtype == object:
		df[col] = df[col].astype(str).str.strip()

target_col = 'Result' if 'Result' in df.columns else 'Anaemic'
X = df.drop(target_col, axis=1)
y = df[target_col]

if 'Sex' in X.columns:
	X = pandas.get_dummies(X, columns=['Sex'], drop_first=True)

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

epochs = 50
model = SGDClassifier(loss='log_loss', random_state=42)
classes = numpy.unique(y_train)

train_accuracies = []
test_accuracies = []

for epoch in range(1, epochs + 1):
	X_train_epoch, y_train_epoch = shuffle(X_train, y_train, random_state=epoch)
	model.partial_fit(X_train_epoch, y_train_epoch, classes=classes)

	train_acc = accuracy_score(y_train, model.predict(X_train))
	test_acc = accuracy_score(y_test, model.predict(X_test))
	train_accuracies.append(train_acc)
	test_accuracies.append(test_acc)
	print(f"Epoch {epoch}/{epochs} - Train Accuracy: {train_acc:.4f}, Test Accuracy: {test_acc:.4f}")

y_pred = model.predict(X_test)

print('Final Accuracy:', accuracy_score(y_test, y_pred))
print('\nConfusion Matrix:\n', confusion_matrix(y_test, y_pred))
print('\nClassification Report:\n', classification_report(y_test, y_pred))

plt.figure(figsize=(8, 4))
plt.plot(range(1, epochs + 1), train_accuracies, label='Train Accuracy')
plt.plot(range(1, epochs + 1), test_accuracies, label='Test Accuracy')
plt.xlabel('Epoch')
plt.ylabel('Accuracy')
plt.title('Accuracy vs Epochs')
plt.legend()
plt.tight_layout()
plt.show()

cm = confusion_matrix(y_test, y_pred)
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
plt.xlabel('Predicted')
plt.ylabel('True')
plt.title('Confusion Matrix')
plt.show()