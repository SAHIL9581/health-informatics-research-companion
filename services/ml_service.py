import logging
import math
import random

from utils.data_utils import try_parse_numeric

logger = logging.getLogger(__name__)


class LogisticRegression:
    def __init__(self, learning_rate=0.01, epochs=1000):
        self.learning_rate = learning_rate
        self.epochs = epochs
        self.weights = None
        self.bias = None
        self.trained = False

    def _sigmoid(self, z):
        z = max(-500, min(500, z))
        return 1.0 / (1.0 + math.exp(-z))

    def fit(self, X, y):
        n_samples = len(X)
        n_features = len(X[0]) if X else 0
        self.weights = [0.0] * n_features
        self.bias = 0.0
        for epoch in range(self.epochs):
            dw = [0.0] * n_features
            db = 0.0
            for i in range(n_samples):
                linear = self.bias
                for j in range(n_features):
                    linear += self.weights[j] * X[i][j]
                pred = self._sigmoid(linear)
                error = pred - y[i]
                for j in range(n_features):
                    dw[j] += error * X[i][j]
                db += error
            for j in range(n_features):
                self.weights[j] -= (self.learning_rate / n_samples) * dw[j]
            self.bias -= (self.learning_rate / n_samples) * db
        self.trained = True

    def predict_proba(self, X):
        results = []
        for sample in X:
            linear = self.bias
            for j in range(len(self.weights)):
                linear += self.weights[j] * sample[j]
            results.append(self._sigmoid(linear))
        return results

    def predict(self, X, threshold=0.5):
        probs = self.predict_proba(X)
        return [1 if p >= threshold else 0 for p in probs]


class DecisionTreeStump:
    def __init__(self, max_depth=3, min_samples=2):
        self.max_depth = max_depth
        self.min_samples = min_samples
        self.tree = None

    def fit(self, X, y):
        n_features = len(X[0]) if X else 0
        indices = list(range(len(X)))
        self.tree = self._build_tree(X, y, indices, n_features, 0)

    def _build_tree(self, X, y, indices, n_features, depth):
        if depth >= self.max_depth or len(indices) < self.min_samples:
            return {"type": "leaf", "value": round(sum(y[i] for i in indices) / len(indices), 4) if indices else 0}
        y_vals = [y[i] for i in indices]
        if len(set(y_vals)) <= 1:
            return {"type": "leaf", "value": y_vals[0]}
        best_gain = -1
        best_feature = None
        best_threshold = None
        for feat in range(n_features):
            values = sorted(set(X[i][feat] for i in indices))
            for t in values:
                left = [i for i in indices if X[i][feat] <= t]
                right = [i for i in indices if X[i][feat] > t]
                if not left or not right:
                    continue
                gain = self._gini_gain(y, indices, left, right)
                if gain > best_gain:
                    best_gain = gain
                    best_feature = feat
                    best_threshold = t
        if best_feature is None or best_gain < 0:
            return {"type": "leaf", "value": round(sum(y[i] for i in indices) / len(indices), 4)}
        left_indices = [i for i in indices if X[i][best_feature] <= best_threshold]
        right_indices = [i for i in indices if X[i][best_feature] > best_threshold]
        return {
            "type": "split",
            "feature": best_feature,
            "threshold": best_threshold,
            "left": self._build_tree(X, y, left_indices, n_features, depth + 1),
            "right": self._build_tree(X, y, right_indices, n_features, depth + 1),
        }

    def _gini_gain(self, y, indices, left, right):
        def gini(idx_list):
            if not idx_list:
                return 0
            p1 = sum(y[i] for i in idx_list) / len(idx_list)
            return 1 - p1 ** 2 - (1 - p1) ** 2
        parent_gini = gini(indices)
        left_gini = gini(left)
        right_gini = gini(right)
        n = len(indices)
        return parent_gini - (len(left) / n) * left_gini - (len(right) / n) * right_gini

    def predict(self, X):
        return [self._predict_one(sample, self.tree) for sample in X]

    def _predict_one(self, sample, node):
        if node["type"] == "leaf":
            return 1 if node["value"] >= 0.5 else 0
        if sample[node["feature"]] <= node["threshold"]:
            return self._predict_one(sample, node["left"])
        return self._predict_one(sample, node["right"])


class RandomForestCustom:
    def __init__(self, n_trees=10, max_depth=3):
        self.n_trees = n_trees
        self.max_depth = max_depth
        self.trees = []

    def fit(self, X, y):
        self.trees = []
        n_samples = len(X)
        for _ in range(self.n_trees):
            bootstrap_indices = [random.randint(0, n_samples - 1) for _ in range(n_samples)]
            X_boot = [X[i] for i in bootstrap_indices]
            y_boot = [y[i] for i in bootstrap_indices]
            tree = DecisionTreeStump(max_depth=self.max_depth)
            tree.fit(X_boot, y_boot)
            self.trees.append(tree)

    def predict(self, X):
        all_preds = []
        for tree in self.trees:
            all_preds.append(tree.predict(X))
        result = []
        for i in range(len(X)):
            votes = [all_preds[t][i] for t in range(self.n_trees)]
            result.append(1 if sum(votes) > self.n_trees / 2 else 0)
        return result


class KNNCustom:
    def __init__(self, k=5):
        self.k = k
        self.X_train = None
        self.y_train = None

    def fit(self, X, y):
        self.X_train = X
        self.y_train = y

    def _distance(self, a, b):
        return math.sqrt(sum((a[i] - b[i]) ** 2 for i in range(len(a))))

    def predict(self, X):
        results = []
        for sample in X:
            dists = []
            for i, train_sample in enumerate(self.X_train):
                dists.append((self._distance(sample, train_sample), self.y_train[i]))
            dists.sort(key=lambda x: x[0])
            neighbors = dists[:self.k]
            votes = sum(1 for _, label in neighbors if label == 1)
            results.append(1 if votes > self.k / 2 else 0)
        return results


class MLService:
    def __init__(self):
        self.models = {
            "Logistic Regression": LogisticRegression,
            "Decision Tree": lambda: DecisionTreeStump(max_depth=5),
            "Random Forest": lambda: RandomForestCustom(n_trees=15, max_depth=4),
            "KNN": lambda: KNNCustom(k=7),
        }

    def prepare_data(self, data, feature_cols=None, target_col="outcome", test_size=0.2, random_state=42):
        if not data:
            raise ValueError("No data provided")
        headers = list(data[0].keys()) if data else []
        if target_col not in headers:
            raise ValueError(f"Target column '{target_col}' not found")
        if feature_cols is None:
            feature_cols = [h for h in headers if h != target_col and h.lower() != "id"]
        X_raw = []
        y_raw = []
        for row in data:
            features = []
            valid = True
            for col in feature_cols:
                v = try_parse_numeric(row.get(col))
                if v is None:
                    valid = False
                    break
                features.append(v)
            target = try_parse_numeric(row.get(target_col))
            if target is None:
                valid = False
            if valid:
                X_raw.append(features)
                y_raw.append(int(target))
        if len(X_raw) < 20:
            raise ValueError(f"Insufficient valid samples after parsing: {len(X_raw)} (need at least 20)")
        combined = list(zip(X_raw, y_raw))
        rng = random.Random(random_state)
        rng.shuffle(combined)
        X_raw, y_raw = zip(*combined) if combined else ([], [])
        X_raw = list(X_raw)
        y_raw = list(y_raw)
        split_idx = int(len(X_raw) * (1 - test_size))
        X_train = X_raw[:split_idx]
        X_test = X_raw[split_idx:]
        y_train = y_raw[:split_idx]
        y_test = y_raw[split_idx:]
        return {
            "X_train": X_train,
            "X_test": X_test,
            "y_train": y_train,
            "y_test": y_test,
            "feature_cols": feature_cols,
            "target_col": target_col,
            "total_samples": len(X_raw),
            "train_samples": len(X_train),
            "test_samples": len(X_test),
        }

    def _compute_metrics(self, y_true, y_pred):
        n = len(y_true)
        tp = sum(1 for i in range(n) if y_true[i] == 1 and y_pred[i] == 1)
        tn = sum(1 for i in range(n) if y_true[i] == 0 and y_pred[i] == 0)
        fp = sum(1 for i in range(n) if y_true[i] == 0 and y_pred[i] == 1)
        fn = sum(1 for i in range(n) if y_true[i] == 1 and y_pred[i] == 0)
        accuracy = (tp + tn) / n if n > 0 else 0
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0
        conf_matrix = {"tp": tp, "tn": tn, "fp": fp, "fn": fn}
        class_report = {
            "0": {"precision": round(tn / (tn + fn) if (tn + fn) > 0 else 0, 4), "recall": round(tn / (tn + fp) if (tn + fp) > 0 else 0, 4), "f1-score": round(2 * tn / (2 * tn + fn + fp) if (2 * tn + fn + fp) > 0 else 0, 4)},
            "1": {"precision": round(precision, 4), "recall": round(recall, 4), "f1-score": round(f1, 4)},
        }
        return {
            "accuracy": round(accuracy, 4),
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1_score": round(f1, 4),
            "confusion_matrix": conf_matrix,
            "classification_report": class_report,
        }

    def run_experiment(self, data, model_name="Logistic Regression", feature_cols=None, target_col="outcome", test_size=0.2, random_state=42):
        if model_name not in self.models:
            raise ValueError(f"Unknown model: {model_name}. Available: {list(self.models.keys())}")
        prepared = self.prepare_data(data, feature_cols, target_col, test_size, random_state)
        model = self.models[model_name]()
        model.fit(prepared["X_train"], prepared["y_train"])
        y_pred = model.predict(prepared["X_test"])
        metrics = self._compute_metrics(prepared["y_test"], y_pred)
        return {
            "model_name": model_name,
            "metrics": metrics,
            "test_size": len(prepared["y_test"]),
            "train_size": len(prepared["y_train"]),
            "total_samples": prepared["total_samples"],
            "feature_cols": prepared["feature_cols"],
            "target_col": prepared["target_col"],
            "y_true": prepared["y_test"],
            "y_pred": y_pred,
        }

    def run_all_models(self, data, feature_cols=None, target_col="outcome", test_size=0.2, random_state=42):
        results = {}
        for name in self.models:
            try:
                result = self.run_experiment(data, name, feature_cols, target_col, test_size, random_state)
                results[name] = result
            except Exception as e:
                logger.error("Model %s failed: %s", name, e)
                results[name] = {"model_name": name, "error": str(e)}
        return results

    def get_available_models(self):
        return list(self.models.keys())
