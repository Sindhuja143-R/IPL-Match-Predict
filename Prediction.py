# Enhanced IPL Match Winner Predictor with Ensemble Models
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.preprocessing import LabelEncoder, StandardScaler
import xgboost as xgb
import lightgbm as lgb
import joblib
import warnings
warnings.filterwarnings('ignore')

class EnhancedIPLPredictor:
    def __init__(self):
        self.models = {}
        self.encoders = {}
        self.scaler = StandardScaler()
        self.feature_importance = {}

    # ----------------- DATA PREPARATION -----------------
    def load_and_prepare_data(self):
        """Load IPL match and delivery data, return enhanced dataset"""
        try:
            matches = pd.read_csv('matches.csv')
            deliveries = pd.read_csv('deliveries.csv')
            if len(matches) < 10:
                print("Warning: Limited data. Accuracy may be low.")
            data = self._create_enhanced_features(matches, deliveries)
            print(f"Enhanced dataset shape: {data.shape}")
            return data
        except Exception as e:
            print(f"Error loading data: {e}")
            return None

    def _create_enhanced_features(self, matches, deliveries):
        data = matches.copy()
        data['season'] = pd.to_numeric(data['season'], errors='coerce').fillna(2008)
        data['date'] = pd.to_datetime(data['date'], errors='coerce')
        data['month'] = data['date'].dt.month.fillna(4)
        data['day_of_week'] = data['date'].dt.dayofweek.fillna(0)

        # Add features
        data = self._add_team_performance_features(data)
        data = self._add_venue_features(data)
        data = self._add_toss_features(data)
        if not deliveries.empty:
            data = self._add_player_form_features(data, deliveries)
        data = self._add_head_to_head_features(data)
        data = self._add_recent_form_features(data)

        # Fill remaining numeric NaNs
        numeric_cols = data.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            data[col] = data[col].fillna(50)
        return data

    # ----------------- FEATURE ENGINEERING -----------------
    def _add_team_performance_features(self, data):
        team_stats = {}
        teams = set(data['team1'].unique()) | set(data['team2'].unique())
        for team in teams:
            wins = len(data[data['winner'] == team])
            matches = len(data[(data['team1'] == team) | (data['team2'] == team)])
            win_rate = (wins / matches * 100) if matches > 0 else 50
            team_stats[team] = {'wins': wins, 'matches': matches, 'win_rate': win_rate}
        data['team1_win_rate'] = data['team1'].map(lambda x: team_stats.get(x, {}).get('win_rate', 50))
        data['team2_win_rate'] = data['team2'].map(lambda x: team_stats.get(x, {}).get('win_rate', 50))
        data['team1_matches'] = data['team1'].map(lambda x: team_stats.get(x, {}).get('matches', 1))
        data['team2_matches'] = data['team2'].map(lambda x: team_stats.get(x, {}).get('matches', 1))
        return data

    def _add_venue_features(self, data):
        venue_stats = {}
        venues = data['venue'].unique()
        teams = set(data['team1'].unique()) | set(data['team2'].unique())
        for venue in venues:
            venue_matches = data[data['venue'] == venue]
            venue_stats[venue] = {}
            for team in teams:
                team_wins = len(venue_matches[venue_matches['winner'] == team])
                team_matches = len(venue_matches[(venue_matches['team1'] == team) | (venue_matches['team2'] == team)])
                venue_stats[venue][team] = {'win_rate': (team_wins / team_matches * 100) if team_matches > 0 else 50}
        data['team1_venue_win_rate'] = data.apply(
            lambda row: venue_stats.get(row['venue'], {}).get(row['team1'], {}).get('win_rate', 50), axis=1)
        data['team2_venue_win_rate'] = data.apply(
            lambda row: venue_stats.get(row['venue'], {}).get(row['team2'], {}).get('win_rate', 50), axis=1)
        return data

    def _add_toss_features(self, data):
        toss_stats = {}
        teams = set(data['team1'].unique()) | set(data['team2'].unique())
        for team in teams:
            toss_wins = len(data[data['toss_winner'] == team])
            toss_winner_wins = len(data[(data['toss_winner'] == team) & (data['winner'] == team)])
            toss_win_rate = (toss_winner_wins / toss_wins * 100) if toss_wins > 0 else 50
            toss_stats[team] = {'toss_win_rate': toss_win_rate}
        data['toss_winner_win_rate'] = data['toss_winner'].map(lambda x: toss_stats.get(x, {}).get('toss_win_rate', 50))
        data['toss_decision_bat'] = (data['toss_decision'] == 'bat').astype(int)
        return data

    def _add_player_form_features(self, data, deliveries):
        # Placeholder: can enhance with real player stats
        data['team1_player_strength'] = 75
        data['team2_player_strength'] = 75
        return data

    def _add_head_to_head_features(self, data):
        h2h_stats = {}
        for _, row in data.iterrows():
            pair = tuple(sorted([row['team1'], row['team2']]))
            if pair not in h2h_stats:
                h2h_stats[pair] = {'team1_wins': 0, 'team2_wins': 0, 'total': 0}
            if row['winner'] == row['team1']:
                h2h_stats[pair]['team1_wins'] += 1
            elif row['winner'] == row['team2']:
                h2h_stats[pair]['team2_wins'] += 1
            h2h_stats[pair]['total'] += 1
        data['team1_h2h_win_rate'] = data.apply(
            lambda row: self._get_h2h_win_rate(row['team1'], row['team2'], h2h_stats), axis=1)
        data['team2_h2h_win_rate'] = data.apply(
            lambda row: self._get_h2h_win_rate(row['team2'], row['team1'], h2h_stats), axis=1)
        return data

    def _get_h2h_win_rate(self, team1, team2, h2h_stats):
        pair = tuple(sorted([team1, team2]))
        if pair in h2h_stats:
            wins = h2h_stats[pair]['team1_wins'] if team1 == pair[0] else h2h_stats[pair]['team2_wins']
            total = h2h_stats[pair]['total']
            return (wins / total * 100) if total > 0 else 50
        return 50

    def _add_recent_form_features(self, data):
        data = data.sort_values('date').reset_index(drop=True)
        data['team1_recent_form'] = data.apply(
            lambda row: self._calculate_recent_form(row['team1'], row.name, data), axis=1)
        data['team2_recent_form'] = data.apply(
            lambda row: self._calculate_recent_form(row['team2'], row.name, data), axis=1)
        return data

    def _calculate_recent_form(self, team, idx, data):
        recent = []
        for i in range(max(0, idx-5), idx):
            match = data.iloc[i]
            if match['team1'] == team or match['team2'] == team:
                recent.append(1 if match['winner'] == team else 0)
        return (sum(recent)/len(recent)*100) if recent else 50

    # ----------------- FEATURE PREPARATION -----------------
    def prepare_features(self, data):
        features = [
            'team1', 'team2', 'toss_winner', 'toss_decision', 'venue',
            'team1_win_rate', 'team2_win_rate', 'team1_matches', 'team2_matches',
            'team1_venue_win_rate', 'team2_venue_win_rate',
            'toss_winner_win_rate', 'toss_decision_bat',
            'team1_player_strength', 'team2_player_strength',
            'team1_h2h_win_rate', 'team2_h2h_win_rate',
            'team1_recent_form', 'team2_recent_form',
            'season', 'month', 'day_of_week'
        ]
        available_features = [f for f in features if f in data.columns]
        X = data[available_features].copy()
        y = data['winner'].copy()

        categorical = ['team1', 'team2', 'toss_winner', 'toss_decision', 'venue']
        for col in [c for c in categorical if c in X.columns]:
            if col not in self.encoders:
                self.encoders[col] = LabelEncoder()
                self.encoders[col].fit(X[col])
            X[col] = self.encoders[col].transform(X[col])
        return X, y

    # ----------------- MODEL TRAINING -----------------
    def create_ensemble_model(self):
        rf = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
        gb = GradientBoostingClassifier(n_estimators=100, random_state=42)
        xgb_model = xgb.XGBClassifier(n_estimators=100, random_state=42, n_jobs=-1)
        lgb_model = lgb.LGBMClassifier(n_estimators=100, random_state=42, n_jobs=-1)
        lr = LogisticRegression(random_state=42, max_iter=1000)
        ensemble = VotingClassifier(
            estimators=[('rf', rf), ('gb', gb), ('xgb', xgb_model), ('lgb', lgb_model), ('lr', lr)],
            voting='soft'
        )
        return ensemble

    def train_models(self, X, y):
        if len(X) < 10:
            X_train, X_test, y_train, y_test = X, X, y, y
        else:
            unique, counts = np.unique(y, return_counts=True)
            can_stratify = all(count >= 2 for count in counts)
            if can_stratify:
                X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
            else:
                X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)

        ensemble = self.create_ensemble_model()
        ensemble.fit(X_train_scaled, y_train)

        y_pred = ensemble.predict(X_test_scaled)
        acc = accuracy_score(y_test, y_pred)
        print(f"Ensemble Accuracy: {acc:.4f}")
        print(classification_report(y_test, y_pred))

        self.models['ensemble'] = ensemble
        rf_model = ensemble.named_estimators_['rf']
        self.feature_importance = dict(zip(X.columns, rf_model.feature_importances_))
        return acc

    def save_models(self):
        joblib.dump(self.models['ensemble'], 'ipl_model.pkl')
        joblib.dump(self.encoders, 'label_encoders.pkl')
        joblib.dump(self.scaler, 'scaler.pkl')
        joblib.dump(self.feature_importance, 'feature_importance.pkl')
        print("Models saved successfully!")

    def train(self):
        data = self.load_and_prepare_data()
        if data is None: return False
        X, y = self.prepare_features(data)
        if len(X) < 5:
            print("Warning: Very limited data. Accuracy may be low.")
        acc = self.train_models(X, y)
        self.save_models()
        print(f"Training completed. Final accuracy: {acc:.4f}")
        return True

    # ----------------- MODEL LOADING AND PREDICTION -----------------
    def load_models(self):
        """Load saved ensemble, encoders, and scaler"""
        self.models['ensemble'] = joblib.load('ipl_model.pkl')
        self.encoders = joblib.load('label_encoders.pkl')
        self.scaler = joblib.load('scaler.pkl')
        print("Models loaded successfully!")

    def predict_match(self, match_dict):
        """Predict winner for a single match"""
        match_data = pd.DataFrame([match_dict])
        # Encode categorical features
        for col, encoder in self.encoders.items():
            if col in match_data.columns:
                match_data[col] = encoder.transform(match_data[col])
        # Scale features
        scaled_data = self.scaler.transform(match_data)
        # Predict
        prediction = self.models['ensemble'].predict(scaled_data)
        return prediction[0]

# ----------------- TRAINING SCRIPT -----------------
def train_model():
    predictor = EnhancedIPLPredictor()
    return predictor.train()

if __name__ == "__main__":
    train_model()

# Your full EnhancedIPLPredictor class comes here (as in the code I rewrote)

if __name__ == "__main__":
    # 1️⃣ Train the model (only once, or whenever you want to retrain)
    train_model()

    # 2️⃣ Create predictor instance and load saved models
    predictor = EnhancedIPLPredictor()
    predictor.load_models()

    # 3️⃣ Prepare a single match dictionary
    match = {
        'team1': 'Mumbai Indians',
        'team2': 'Chennai Super Kings',
        'toss_winner': 'Mumbai Indians',
        'toss_decision': 'bat',
        'venue': 'Wankhede Stadium',
        'team1_win_rate': 60,
        'team2_win_rate': 55,
        'team1_matches': 100,
        'team2_matches': 95,
        'team1_venue_win_rate': 65,
        'team2_venue_win_rate': 50,
        'toss_winner_win_rate': 55,
        'toss_decision_bat': 1,
        'team1_player_strength': 75,
        'team2_player_strength': 72,
        'team1_h2h_win_rate': 58,
        'team2_h2h_win_rate': 42,
        'team1_recent_form': 70,
        'team2_recent_form': 65,
        'season': 2023,
        'month': 4,
        'day_of_week': 2
    }

    # 4️⃣ Predict the winner
    winner = predictor.predict_match(match)
    print("Predicted winner:", winner)

