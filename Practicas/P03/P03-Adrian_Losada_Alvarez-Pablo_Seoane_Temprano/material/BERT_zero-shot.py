import pandas as pd
from sklearn.model_selection import train_test_split
from transformers import pipeline
from sklearn.metrics import accuracy_score, classification_report

# Cargar el dataset 'hoteis.csv'
data = pd.read_csv('./hoteis.csv', encoding='utf-8')

# División del dataset en conjuntos de entrenamiento y prueba
X_train, X_test, y_train, y_test = train_test_split(data['comentario'], data['etiqueta'], test_size=0.1)

# Cargar el modelo de BERT para análisis de sentimiento multilingüe en modo zero-shot
classifier_bert = pipeline("sentiment-analysis", model="nlptown/bert-base-multilingual-uncased-sentiment", truncation=True)

# Aplicar el clasificador a los datos de prueba
results_bert = classifier_bert(X_test.tolist())

# Convertir los resultados de BERT en etiquetas binarias (0 para negativo, 1 para positivo)
y_pred_bert = [1 if result['label'] == '5 stars' else 0 for result in results_bert]

# Evaluación de BERT en modo zero-shot
print("BERT Zero-Shot Accuracy:", accuracy_score(y_test, y_pred_bert))
print("BERT Zero-Shot Classification Report:\n", classification_report(y_test, y_pred_bert))