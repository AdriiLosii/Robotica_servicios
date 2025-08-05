import pandas as pd
from sklearn.model_selection import train_test_split
from transformers import BertTokenizer, BertForSequenceClassification, Trainer, TrainingArguments
from datasets import Dataset
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
import os
import pickle

# 1. Cargar el dataset y tomar una muestra para entrenamiento rápido
data = pd.read_csv('./hoteis.csv', encoding='utf-8')
data = data.sample(frac=0.1, random_state=42)  # Usa solo el 10% de los datos para acelerar el entrenamiento
data['etiqueta'] = data['etiqueta'].astype(int)

# Dividir el dataset en entrenamiento y validación
train_texts, val_texts, train_labels, val_labels = train_test_split(
    data['comentario'].tolist(), data['etiqueta'].tolist(), test_size=0.1, random_state=42
)

# 2. Cargar el tokenizer y tokenizar los textos
model_name = "bert-base-multilingual-cased"
tokenizer = BertTokenizer.from_pretrained(model_name)

train_encodings = tokenizer(train_texts, truncation=True, padding=True, max_length=64)  # max_length reducido
val_encodings = tokenizer(val_texts, truncation=True, padding=True, max_length=64)

# Convertir a formato Dataset
train_dataset = Dataset.from_dict({'input_ids': train_encodings['input_ids'], 'attention_mask': train_encodings['attention_mask'], 'labels': train_labels})
val_dataset = Dataset.from_dict({'input_ids': val_encodings['input_ids'], 'attention_mask': val_encodings['attention_mask'], 'labels': val_labels})

# 3. Cargar el modelo BERT para clasificación de secuencia
model = BertForSequenceClassification.from_pretrained(model_name, num_labels=2)

# 4. Definir métricas de evaluación
def compute_metrics(pred):
    labels = pred.label_ids
    preds = pred.predictions.argmax(-1)
    precision, recall, f1, _ = precision_recall_fscore_support(labels, preds, average='binary')
    acc = accuracy_score(labels, preds)
    return {'accuracy': acc, 'f1': f1, 'precision': precision, 'recall': recall}

# Crear el directorio de salida si no existe
output_dir = './results/'
if not os.path.exists(output_dir):
    os.makedirs(output_dir)

# 5. Definir los argumentos de entrenamiento
training_args = TrainingArguments(
    output_dir=output_dir,
    evaluation_strategy="epoch",
    learning_rate=2e-5,
    per_device_train_batch_size=16,
    per_device_eval_batch_size=16,
    num_train_epochs=10,
    weight_decay=0.01,
    logging_dir='./logs',
)

# 6. Inicializar el Trainer
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=val_dataset,
    tokenizer=tokenizer,
    compute_metrics=compute_metrics
)

# 7. Entrenar el modelo
trainer.train()

# 8. Guardar el modelo fine-tuneado
with open('BERT_model.pkl', 'wb') as model_file:
    pickle.dump(model, model_file)
model.save_pretrained('./bert_model')
tokenizer.save_pretrained('./bert_model')