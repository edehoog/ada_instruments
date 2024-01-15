import os
import sounddevice as sd
import scipy.io.wavfile as wav
import librosa
import numpy as np
import tensorflow as tf
from tensorflow.keras.layers import Input, Conv2D, MaxPooling2D, Flatten, Dense
from tensorflow.keras.models import Model
from tensorflow.keras.optimizers import Adam
from sklearn.model_selection import train_test_split
from tensorflow.keras.utils import to_categorical
from tensorflow.image import resize
from tensorflow.keras.models import load_model

import logging

logger = logging.getLogger(__name__)


class BionicEar:
    def __init__(self, sample_rate=44100, channels=1):
        self.sample_rate = sample_rate
        self.channels = channels

    def record_sound(self, duration, file_path=None, return_wav=False):
        recording = sd.rec(int(duration * self.sample_rate), samplerate=self.sample_rate, channels=self.channels)

        sd.wait()

        if file_path is not None:
            wav.write(file_path, self.sample_rate, recording)

        if return_wav:
            return recording
        else:
            return None


class EarTraining:
    def __init__(self, data_path, model_save_path, classes, data_shape=(128, 128)):
        self.data_path = data_path
        self.model_save_path = model_save_path
        self.classes = classes
        self.data_shape = data_shape
        self.model = None

    def create_model(self):
        # Split data into training and testing sets
        data, labels = self.load_and_preprocess_data()
        labels = to_categorical(labels, num_classes=len(self.classes))  # Convert labels to one-hot encoding
        X_train, X_test, y_train, y_test = train_test_split(data, labels, test_size=0.2, random_state=42)

        # Create a neural network model
        input_shape = X_train[0].shape
        input_layer = Input(shape=input_shape)
        x = Conv2D(32, (3, 3), activation='relu')(input_layer)
        x = MaxPooling2D((2, 2))(x)
        x = Conv2D(64, (3, 3), activation='relu')(x)
        x = MaxPooling2D((2, 2))(x)
        x = Flatten()(x)
        x = Dense(64, activation='relu')(x)
        output_layer = Dense(len(self.classes), activation='softmax')(x)
        model = Model(input_layer, output_layer)

        # Compile the model
        model.compile(optimizer=Adam(learning_rate=0.001), loss='categorical_crossentropy', metrics=['accuracy'])

        # Train the model
        model.fit(X_train, y_train, epochs=200, batch_size=32, validation_data=(X_test, y_test))

        test_accuracy = model.evaluate(X_test, y_test, verbose=0)
        logger.info(f"accuracy = {test_accuracy[1]}")

        # Save the model
        model.save(self.model_save_path)

    def load_and_preprocess_data(self):
        data = []
        labels = []

        for i, class_name in enumerate(self.classes):
            class_dir = os.path.join(self.data_path, class_name)
            for filename in os.listdir(class_dir):
                if filename.endswith('.wav'):
                    file_path = os.path.join(class_dir, filename)
                    audio_data, sample_rate = librosa.load(file_path, sr=None)
                    # Perform preprocessing (e.g., convert to Mel spectrogram and resize)
                    mel_spectrogram = librosa.feature.melspectrogram(y=audio_data, sr=sample_rate)
                    mel_spectrogram = resize(np.expand_dims(mel_spectrogram, axis=-1), self.data_shape)
                    data.append(mel_spectrogram)
                    labels.append(i)

        return np.array(data), np.array(labels)

    def load_model(self):
        if self.model is None:
            self.model = load_model(self.model_save_path)
        else:
            logger.error("Model already loaded")

    def classify_audio(self, audio=None, sample_rate=None, audio_path=None):
        if self.model is None:
            return

        if audio is None:
            audio, sample_rate = librosa.load(audio_path, sr=None)
        mel_spectrogram = librosa.feature.melspectrogram(y=audio, sr=sample_rate)
        mel_spectrogram = resize(np.expand_dims(mel_spectrogram, axis=-1), self.data_shape)
        mel_spectrogram = tf.reshape(mel_spectrogram, (1,) + self.data_shape + (1,))

        predictions = self.model.predict(mel_spectrogram)
        class_probabilities = predictions[0]
        predicted_class_index = np.argmax(class_probabilities)
        predicted_class = self.classes[predicted_class_index]

        return predicted_class, predicted_class_index, self.classes, class_probabilities
