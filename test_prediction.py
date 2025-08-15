#!/usr/bin/env python3
"""
Test script to verify prediction functionality
"""
import pandas as pd
import numpy as np
import joblib
import os

def test_prediction():
    """Test the prediction functionality"""
    try:
        # Check if model files exist
        model_file = 'ipl_model.pkl'
        encoders_file = 'label_encoders.pkl'
        scaler_file = 'scaler.pkl'
        
        if not all(os.path.exists(f) for f in [model_file, encoders_file, scaler_file]):
            print("❌ Model files not found!")
            return False
        
        # Load model components
        print("Loading model components...")
        model = joblib.load(model_file)
        encoders = joblib.load(encoders_file)
        scaler = joblib.load(scaler_file)
        
        # Load data
        print("Loading data...")
        matches = pd.read_csv('matches.csv')
        
        # Test prediction with sample data
        print("Testing prediction...")
        
        # Get unique teams and venues
        teams = list(set(matches['team1'].unique()) | set(matches['team2'].unique()))
        venues = list(matches['venue'].unique())
        
        if len(teams) >= 2 and len(venues) > 0:
            team1 = teams[0]
            team2 = teams[1]
            venue = venues[0]
            toss_winner = team1
            toss_decision = 'bat'
            
            print(f"Testing prediction: {team1} vs {team2} at {venue}")
            
            # Create test data
            current_date = pd.Timestamp.now()
            test_row = pd.DataFrame({
                'id': [9999],
                'season': [current_date.year],
                'city': ['Unknown'],
                'date': [current_date],
                'team1': [team1],
                'team2': [team2],
                'toss_winner': [toss_winner],
                'toss_decision': [toss_decision],
                'result': ['normal'],
                'dl_applied': [0],
                'winner': [team1],
                'win_by_runs': [0],
                'win_by_wickets': [0],
                'player_of_match': ['Unknown'],
                'venue': [venue],
                'umpire1': ['Unknown'],
                'umpire2': ['Unknown'],
                'umpire3': [None]
            })
            
            # Combine with historical data
            combined_data = pd.concat([matches, test_row], ignore_index=True)
            
            # Apply feature engineering (simplified version)
            combined_data['season'] = pd.to_numeric(combined_data['season'], errors='coerce')
            combined_data['date'] = pd.to_datetime(combined_data['date'], errors='coerce')
            combined_data['month'] = combined_data['date'].dt.month
            combined_data['day_of_week'] = combined_data['date'].dt.dayofweek
            
            # Fill missing values
            combined_data['season'] = combined_data['season'].fillna(2008)
            combined_data['month'] = combined_data['month'].fillna(4)
            combined_data['day_of_week'] = combined_data['day_of_week'].fillna(0)
            
            # Add basic features
            combined_data['team1_win_rate'] = 50
            combined_data['team2_win_rate'] = 50
            combined_data['team1_matches'] = 1
            combined_data['team2_matches'] = 1
            combined_data['team1_venue_win_rate'] = 50
            combined_data['team2_venue_win_rate'] = 50
            combined_data['toss_winner_win_rate'] = 50
            combined_data['toss_decision_bat'] = (combined_data['toss_decision'] == 'bat').astype(int)
            combined_data['team1_player_strength'] = 75
            combined_data['team2_player_strength'] = 75
            combined_data['team1_h2h_win_rate'] = 50
            combined_data['team2_h2h_win_rate'] = 50
            combined_data['team1_recent_form'] = 50
            combined_data['team2_recent_form'] = 50
            
            # Get prediction row
            prediction_features = combined_data.iloc[-1:]
            
            # Select features
            feature_columns = [
                'team1', 'team2', 'toss_winner', 'toss_decision', 'venue',
                'team1_win_rate', 'team2_win_rate', 'team1_matches', 'team2_matches',
                'team1_venue_win_rate', 'team2_venue_win_rate',
                'toss_winner_win_rate', 'toss_decision_bat',
                'team1_player_strength', 'team2_player_strength',
                'team1_h2h_win_rate', 'team2_h2h_win_rate',
                'team1_recent_form', 'team2_recent_form',
                'season', 'month', 'day_of_week'
            ]
            
            available_features = [col for col in feature_columns if col in prediction_features.columns]
            X_pred = prediction_features[available_features]
            
            print(f"Features used: {len(available_features)}")
            
            # Encode categorical variables with safe mapping
            categorical_columns = ['team1', 'team2', 'toss_winner', 'toss_decision', 'venue']
            available_categorical = [col for col in categorical_columns if col in X_pred.columns]
            
            for col in available_categorical:
                if col in encoders:
                    X_pred[col] = X_pred[col].apply(
                        lambda x: encoders[col].transform([x])[0] if x in encoders[col].classes_ else -1
                    )
            
            # Scale features
            X_pred_scaled = scaler.transform(X_pred)
            
            # Make prediction
            prediction_proba = model.predict_proba(X_pred_scaled)[0]
            predicted_class = model.predict(X_pred_scaled)[0]
            
            # Convert back to team name safely
            if 'team1' in encoders and predicted_class in range(len(encoders['team1'].classes_)):
                predicted_winner = encoders['team1'].inverse_transform([predicted_class])[0]
            else:
                predicted_winner = f"Team ID {predicted_class}"  # fallback for unseen label
            
            print(f"✅ Prediction successful!")
            print(f"Predicted winner: {predicted_winner}")
            print(f"Confidence: {max(prediction_proba):.2%}")
            print(f"All probabilities: {prediction_proba}")
            
            return True
        else:
            print("❌ Not enough data for testing")
            return False
            
    except Exception as e:
        print(f"❌ Error during testing: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_prediction()
    if success:
        print("\n🎉 Prediction test passed!")
    else:
        print("\n❌ Prediction test failed!")
        exit(1)
    exit(0)