import os
import pickle
import cv2
import numpy as np
import tensorflow as tf
from pathlib import Path
from tensorflow.keras.applications import MobileNetV3Large
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout, BatchNormalization, Input
from tensorflow.keras.models import Model
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau

BASE_DIR = Path(__file__).resolve().parent
DATASET_DIR = BASE_DIR / "dataset_classes"

CLASS_NAMES = sorted([d.name for d in DATASET_DIR.iterdir() if d.is_dir()])
NUM_CLASSES = len(CLASS_NAMES)

print(f"Loaded {NUM_CLASSES} classes: {CLASS_NAMES}")

def augment_image(image_bgr):
    """Applies realistic image transformations for eye disease images."""
    h, w, c = image_bgr.shape
    img = image_bgr.copy()

    # 1. Random rotation
    angle = np.random.uniform(-25, 25)
    M = cv2.getRotationMatrix2D((w // 2, h // 2), angle, scale=np.random.uniform(0.88, 1.12))
    img = cv2.warpAffine(img, M, (w, h), borderMode=cv2.BORDER_REFLECT)

    # 2. Random horizontal flip
    if np.random.rand() > 0.5:
        img = cv2.flip(img, 1)

    # 3. Random vertical flip (for OCT scans/fundus orient variations)
    if np.random.rand() > 0.7:
        img = cv2.flip(img, 0)

    # 4. Random brightness & contrast adjustment
    alpha = np.random.uniform(0.75, 1.35)  # Contrast
    beta = np.random.uniform(-30, 30)     # Brightness
    img = cv2.convertScaleAbs(img, alpha=alpha, beta=beta)

    # 5. Occasional subtle Gaussian blur or sharpening
    r = np.random.rand()
    if r < 0.25:
        img = cv2.GaussianBlur(img, (3, 3), 0)
    elif r < 0.45:
        # CLAHE contrast enhancement
        lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=np.random.uniform(1.5, 3.5), tileGridSize=(8, 8))
        l = clahe.apply(l)
        img = cv2.cvtColor(cv2.merge((l, a, b)), cv2.COLOR_LAB2BGR)

    # 6. Subtle Gaussian noise
    if np.random.rand() < 0.3:
        noise = np.random.normal(0, np.random.uniform(5, 15), img.shape)
        img = np.clip(img + noise, 0, 255).astype(np.uint8)

    return img

def load_and_augment_dataset(samples_per_class=120, target_size=(224, 224)):
    np.random.seed(42)
    tf.random.set_seed(42)

    X_list = []
    y_list = []

    for class_idx, class_name in enumerate(CLASS_NAMES):
        class_folder = DATASET_DIR / class_name
        ref_files = list(class_folder.glob("*.jpg")) + list(class_folder.glob("*.png"))
        
        if not ref_files:
            raise FileNotFoundError(f"No reference images found in {class_folder}")

        print(f"Processing class [{class_idx:02d}/{NUM_CLASSES-1}] {class_name:30s} with {len(ref_files)} ref image(s)...")

        ref_images = []
        for ref_file in ref_files:
            bgr = cv2.imread(str(ref_file))
            if bgr is not None:
                ref_images.append(bgr)

        if not ref_images:
            raise ValueError(f"Could not load any valid images for class {class_name}")

        for i in range(samples_per_class):
            base_img = ref_images[i % len(ref_images)]
            aug_img = augment_image(base_img)
            resized = cv2.resize(aug_img, target_size)
            rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
            
            X_list.append(rgb)  # uint8 keeps RAM low
            y_list.append(class_idx)

    X = np.array(X_list, dtype=np.uint8)
    y = tf.keras.utils.to_categorical(y_list, num_classes=NUM_CLASSES)

    print(f"\nGenerated dataset of shape X={X.shape}, y={y.shape}")
    return X, y

def build_transfer_learning_model(num_classes):
    base_model = MobileNetV3Large(
        input_shape=(224, 224, 3),
        include_top=False,
        weights='imagenet',
        pooling='avg'
    )
    base_model.trainable = True

    # Fine-tune the top 50 layers
    for layer in base_model.layers[:-50]:
        layer.trainable = False

    inputs = Input(shape=(224, 224, 3))
    # Preprocess inputs for MobileNetV3
    x = tf.keras.applications.mobilenet_v3.preprocess_input(inputs)
    x = base_model(x)
    x = BatchNormalization()(x)
    x = Dense(512, activation='relu')(x)
    x = Dropout(0.4)(x)
    x = Dense(256, activation='relu')(x)
    x = Dropout(0.3)(x)
    outputs = Dense(num_classes, activation='softmax', name='disease_predictions')(x)

    model = Model(inputs=inputs, outputs=outputs)
    model.compile(
        optimizer=Adam(learning_rate=1e-4),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    return model

def main():
    print("=== Training Eye Disease Classification Model ===")
    X_data, y_data = load_and_augment_dataset(samples_per_class=150, target_size=(224, 224))

    # Shuffle dataset
    perm = np.random.permutation(len(X_data))
    X_data, y_data = X_data[perm], y_data[perm]

    split_idx = int(0.85 * len(X_data))
    X_train, X_val = X_data[:split_idx], X_data[split_idx:]
    y_train, y_val = y_data[:split_idx], y_data[split_idx:]

    print(f"Train samples: {len(X_train)}, Validation samples: {len(X_val)}")

    model = build_transfer_learning_model(NUM_CLASSES)
    print(f"Model built: {model.count_params():,} parameters")

    callbacks = [
        ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=2, verbose=1),
        EarlyStopping(monitor='val_loss', patience=5, restore_best_weights=True, verbose=1)
    ]

    def make_ds(X, y, shuffle):
        ds = tf.data.Dataset.from_tensor_slices((X, y))
        if shuffle:
            ds = ds.shuffle(2048, seed=42)
        return ds.map(lambda a, b: (tf.cast(a, tf.float32), b)).batch(16).prefetch(2)

    train_ds = make_ds(X_train, y_train, True)
    val_ds = make_ds(X_val, y_val, False)

    history = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=15,
        callbacks=callbacks
    )

    val_loss, val_acc = model.evaluate(val_ds, verbose=0)
    print(f"\nFinal Validation Accuracy across all {NUM_CLASSES} classes: {val_acc * 100:.2f}%")

    # Check: every original (un-augmented) reference image must be recognised
    print("\n=== Reference image check ===")
    wrong = 0
    for idx, cname in enumerate(CLASS_NAMES):
        for f in sorted((DATASET_DIR / cname).glob("*.*")):
            bgr = cv2.imread(str(f))
            if bgr is None:
                continue
            rgb = cv2.cvtColor(cv2.resize(bgr, (224, 224)), cv2.COLOR_BGR2RGB).astype(np.float32)
            p = model.predict(rgb[None], verbose=0)[0]
            ok = int(np.argmax(p)) == idx
            wrong += 0 if ok else 1
            print(f"{'OK ' if ok else 'BAD'} {cname:28s} -> {CLASS_NAMES[int(np.argmax(p))]:28s} {p.max()*100:5.1f}%  {f.name}")
    print(f"Reference images misclassified: {wrong}")

    model_path = BASE_DIR / "Trained_Eye_disease_model_v2.keras"
    model.save(model_path)
    print(f"Saved trained multi-class model to {model_path}")

    hist_dict = history.history
    with open(BASE_DIR / "Training_history_v2.pkl", "wb") as f:
        pickle.dump(hist_dict, f)

    # Save class list to a text file / JSON for app loading
    with open(BASE_DIR / "class_labels.txt", "w") as f:
        for c in CLASS_NAMES:
            f.write(f"{c}\n")
    print(f"Saved class labels list ({len(CLASS_NAMES)} classes) to class_labels.txt")

if __name__ == "__main__":
    main()
