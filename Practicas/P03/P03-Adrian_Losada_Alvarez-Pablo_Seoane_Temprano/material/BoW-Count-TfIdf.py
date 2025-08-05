import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from sklearn.neural_network import MLPClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import pickle
import nltk
from nltk.corpus import stopwords


# Cargar el dataset 'hoteis.csv'
data = pd.read_csv('./hoteis.csv', encoding='utf-8')

# División del dataset en conjuntos de entrenamiento y prueba
X_train, X_test, y_train, y_test = train_test_split(data['comentario'], data['etiqueta'], test_size=0.1)

# Descargar las stopwords de NLTK si es necesario
nltk.download('stopwords')
spanish_stopwords = stopwords.words('spanish')

# Inicializar CountVectorizer para transformar comentarios en una bolsa de palabras
# Sin optimizar
# vectorizer = CountVectorizer()

# Optimizada
# vectorizer = CountVectorizer(
#     lowercase=True,                 # Convierte el texto a minúsculas
#     stop_words=spanish_stopwords,   # Elimina palabras comunes en español
#     max_df=0.85,                    # Excluye términos que aparecen en más del 85% de los documentos (muy comunes)
#     min_df=5,                       # Incluye solo términos que aparecen en al menos 5 documentos (elimina términos raros)
#     max_features=2000,              # Limita el vocabulario a las 2000 palabras más frecuentes
#     ngram_range=(1, 2),             # Incluye unigramas y bigramas
#     binary=True                     # Representación binaria
# )

# Inicializar TfidfVectorizer para transformar comentarios en una bolsa de palabras
# Sin optimizar
# vectorizer = TfidfVectorizer()

# Optimizada
vectorizer = TfidfVectorizer(
    lowercase=True,                 # Convierte el texto a minúsculas
    stop_words=spanish_stopwords,   # Elimina palabras comunes en español
    max_df=0.85,                    # Excluye términos que aparecen en más del 85% de los documentos (muy comunes)
    min_df=5,                       # Incluye solo términos que aparecen en al menos 5 documentos (elimina términos raros)
    max_features=2000,              # Limita el vocabulario a las 2000 palabras más frecuentes
    ngram_range=(1, 2),             # Incluye unigramas y bigramas
    binary=True                     # Representación binaria
)

X_train_vectorized = vectorizer.fit_transform(X_train)
X_test_vectorized = vectorizer.transform(X_test)

# Definir y entrenar los clasificadores
classifiers = {
    'Logistic Regression': LogisticRegression(),
    'Decision Tree': DecisionTreeClassifier(),
    'Random Forest': RandomForestClassifier(),
    'Support Vector Machine': SVC(),
    'Multi-layer Perceptron': MLPClassifier(max_iter=100)
}

# Entrenar, evaluar y guardar cada modelo
for name, model in classifiers.items():
    print(f"\nTraining {name}...")
    model.fit(X_train_vectorized, y_train)
    
    # Evaluación del modelo
    y_pred = model.predict(X_test_vectorized)
    print(f"\n{name} Accuracy: {accuracy_score(y_test, y_pred)}")
    print(f"{name} Classification Report:\n", classification_report(y_test, y_pred))
    
    # Guardar el modelo entrenado
    with open(f'{name.replace(" ", "_").lower()}_TfidfV_model.pkl', 'wb') as model_file:
        pickle.dump(model, model_file)

# Guardar el vectorizador para uso futuro
with open('tfidf_vectorizer.pkl', 'wb') as vectorizer_file:
    pickle.dump(vectorizer, vectorizer_file)