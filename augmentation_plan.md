# Pakistani Currency Reader — Data Augmentation Plan

## 1. Dataset Information

- Project: Pakistani Currency Reader
- Purpose: Recognize Pakistani currency notes and speak their value aloud for blind and visually impaired users.
- Main dataset: Pakistani currency image dataset.
- Total cleaned images: 3,889
- Training images: 2,721
- Validation images: 584
- Test images: 584

### Classes

The dataset contains eight classes:

1. 10
2. 20
3. 50
4. 100
5. 500
6. 1000
7. 5000
8. not_a_note

## 2. Planned Data Augmentation

The following augmentations are planned to help the model recognize notes under different real-world camera conditions.

### A. Rotation
Apply small random rotations to simulate notes photographed at different angles.

### B. Dim Lighting
Reduce image brightness to simulate photographs taken in low-light conditions.

### C. Blur
Apply mild blur to simulate camera focus problems or slightly unclear photographs.

### D. Crop
Apply small random crops while ensuring that enough of the banknote remains visible for correct classification.

## 3. Data Leakage Prevention

- Apply augmentation only to training images.
- Keep validation and test images unchanged for fair evaluation.
- Keep identified duplicate or near-duplicate images in the same split.
- Do not use the test set to train or tune the model.
- Keep the second dataset separate for external testing.

## 4. Work Status

- Main dataset downloaded and organized into eight classes.
- Two exact duplicate copies excluded from the cleaned dataset.
- Training, validation, and test splits created.
- Some possible near-duplicate images still require review.
- Second dataset acquisition and overlap checking are pending.
- Augmentation is planned but has not yet been implemented.

## 5. Handover to Member B

Provide the cleaned, split dataset and explain the class names, split structure, duplicate-cleaning process, and remaining limitations.

Member B will implement the planned training augmentations and evaluate whether they improve model performance.
