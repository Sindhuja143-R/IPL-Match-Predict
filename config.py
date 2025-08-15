# Configuration file for Enhanced IPL Match Predictor
import os
from datetime import timedelta

class Config:
    """Configuration class for the IPL Match Predictor"""
    
    # Application Settings
    APP_NAME = "Enhanced IPL Match Winner Predictor"
    APP_VERSION = "2.0.0"
    DEBUG = False
    
    # Data Settings
    DATA_DIR = "."
    MATCHES_FILE = "matches.csv"
    DELIVERIES_FILE = "deliveries.csv"
    
    # Model Settings
    MODEL_DIR = "."
    MODEL_FILES = {
        'ensemble': 'ipl_model.pkl',
        'encoders': 'label_encoders.pkl',
        'scaler': 'scaler.pkl',
        'feature_importance': 'feature_importance.pkl'
    }
    
    # ML Model Parameters
    ML_CONFIG = {
        'random_state': 42,
        'test_size': 0.2,
        'n_estimators': 200,
        'max_depth': 10,
        'learning_rate': 0.1,
        'cross_validation_folds': 5
    }
    
    # Feature Engineering Settings
    FEATURE_CONFIG = {
        'recent_form_matches': 5,  # Number of recent matches to consider for form
        'venue_performance_weight': 0.25,
        'toss_impact_weight': 0.2,
        'recent_form_weight': 0.25,
        'overall_performance_weight': 0.3
    }
    
    # Caching Settings
    CACHE_CONFIG = {
        'data_cache_timeout': 3600,  # 1 hour
        'model_cache_timeout': 86400,  # 24 hours
        'prediction_cache_timeout': 1800,  # 30 minutes
        'max_cache_size': 100  # Maximum number of cached items
    }
    
    # UI/UX Settings
    UI_CONFIG = {
        'max_display_teams': 20,
        'max_display_venues': 15,
        'max_display_predictions': 10,
        'chart_height': 600,
        'chart_width': 800
    }
    
    # Export Settings
    EXPORT_CONFIG = {
        'supported_formats': ['csv', 'pdf', 'excel'],
        'default_format': 'csv',
        'max_export_rows': 10000
    }
    
    # Future Enhancement Settings
    FUTURE_CONFIG = {
        # Real-time data integration
        'enable_live_data': False,
        'live_data_update_interval': 300,  # 5 minutes
        'live_data_sources': [
            'espn_cricinfo',
            'cricbuzz',
            'icc_official'
        ],
        
        # Deep Learning models
        'enable_deep_learning': False,
        'dl_model_types': [
            'neural_network',
            'lstm',
            'transformer'
        ],
        'dl_training_config': {
            'epochs': 100,
            'batch_size': 32,
            'learning_rate': 0.001,
            'early_stopping_patience': 10
        },
        
        # Fantasy Cricket Support
        'enable_fantasy_cricket': False,
        'fantasy_config': {
            'max_players_per_team': 11,
            'player_categories': ['batsman', 'bowler', 'all_rounder', 'wicket_keeper'],
            'budget_constraints': True,
            'max_budget': 100
        },
        
        # Mobile Optimization
        'mobile_optimization': False,
        'responsive_design': True,
        
        # API Integration
        'enable_api': False,
        'api_rate_limit': 100,  # requests per hour
        'api_endpoints': {
            'predictions': '/api/v1/predict',
            'analytics': '/api/v1/analytics',
            'reports': '/api/v1/reports'
        }
    }
    
    # Weather and Pitch Conditions (Future Enhancement)
    WEATHER_CONFIG = {
        'enable_weather_integration': False,
        'weather_api_key': os.getenv('WEATHER_API_KEY', ''),
        'weather_update_interval': 1800,  # 30 minutes
        'weather_impact_weight': 0.15
    }
    
    # Performance Monitoring
    PERFORMANCE_CONFIG = {
        'enable_monitoring': False,
        'log_predictions': True,
        'log_accuracy': True,
        'performance_metrics': [
            'prediction_accuracy',
            'response_time',
            'model_confidence',
            'user_satisfaction'
        ]
    }
    
    @classmethod
    def get_model_path(cls, model_type):
        """Get full path for a model file"""
        return os.path.join(cls.MODEL_DIR, cls.MODEL_FILES.get(model_type, ''))
    
    @classmethod
    def get_data_path(cls, file_type):
        """Get full path for a data file"""
        return os.path.join(cls.DATA_DIR, cls.DATA_FILES.get(file_type, ''))
    
    @classmethod
    def is_feature_enabled(cls, feature_name):
        """Check if a feature is enabled"""
        if feature_name == 'live_data':
            return cls.FUTURE_CONFIG['enable_live_data']
        elif feature_name == 'deep_learning':
            return cls.FUTURE_CONFIG['enable_deep_learning']
        elif feature_name == 'fantasy_cricket':
            return cls.FUTURE_CONFIG['enable_fantasy_cricket']
        elif feature_name == 'weather_integration':
            return cls.WEATHER_CONFIG['enable_weather_integration']
        elif feature_name == 'performance_monitoring':
            return cls.PERFORMANCE_CONFIG['enable_monitoring']
        return False
    
    @classmethod
    def get_cache_timeout(cls, cache_type):
        """Get cache timeout for a specific cache type"""
        return cls.CACHE_CONFIG.get(f'{cache_type}_cache_timeout', 3600)
    
    @classmethod
    def get_ui_setting(cls, setting_name):
        """Get UI setting value"""
        return cls.UI_CONFIG.get(setting_name, None)
    
    @classmethod
    def get_ml_setting(cls, setting_name):
        """Get ML setting value"""
        return cls.ML_CONFIG.get(setting_name, None)
    
    @classmethod
    def get_feature_weight(cls, feature_name):
        """Get feature weight for prediction"""
        return cls.FEATURE_CONFIG.get(f'{feature_name}_weight', 0.0)

# Environment-specific configurations
class DevelopmentConfig(Config):
    """Development environment configuration"""
    DEBUG = True
    CACHE_CONFIG = {
        'data_cache_timeout': 300,  # 5 minutes for development
        'model_cache_timeout': 3600,  # 1 hour
        'prediction_cache_timeout': 300,  # 5 minutes
        'max_cache_size': 50
    }

class ProductionConfig(Config):
    """Production environment configuration"""
    DEBUG = False
    CACHE_CONFIG = {
        'data_cache_timeout': 7200,  # 2 hours
        'model_cache_timeout': 86400,  # 24 hours
        'prediction_cache_timeout': 3600,  # 1 hour
        'max_cache_size': 200
    }
    
    # Enable production features
    FUTURE_CONFIG = {
        **Config.FUTURE_CONFIG,
        'enable_live_data': True,
        'enable_deep_learning': True,
        'enable_fantasy_cricket': True,
        'mobile_optimization': True,
        'enable_api': True
    }

class TestingConfig(Config):
    """Testing environment configuration"""
    DEBUG = True
    CACHE_CONFIG = {
        'data_cache_timeout': 60,  # 1 minute for testing
        'model_cache_timeout': 300,  # 5 minutes
        'prediction_cache_timeout': 60,  # 1 minute
        'max_cache_size': 10
    }

# Configuration factory
def get_config(environment='development'):
    """Get configuration based on environment"""
    configs = {
        'development': DevelopmentConfig,
        'production': ProductionConfig,
        'testing': TestingConfig
    }
    return configs.get(environment, DevelopmentConfig)

# Default configuration
config = get_config(os.getenv('ENVIRONMENT', 'development'))

if __name__ == "__main__":
    # Test configuration
    print(f"App Name: {config.APP_NAME}")
    print(f"Version: {config.APP_VERSION}")
    print(f"Debug Mode: {config.DEBUG}")
    print(f"Live Data Enabled: {config.is_feature_enabled('live_data')}")
    print(f"Deep Learning Enabled: {config.is_feature_enabled('deep_learning')}")
    print(f"Cache Timeout: {config.get_cache_timeout('data')} seconds")
