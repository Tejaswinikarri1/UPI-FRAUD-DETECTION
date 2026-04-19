import logging
from datetime import datetime, timedelta
from app import db
from models import User, Transaction, UPIValidation, ScreenshotValidation, QRValidation, FraudAlert
from sqlalchemy import text, func
from sqlalchemy.exc import SQLAlchemyError

logger = logging.getLogger(__name__)

class DatabaseManager:
    """Enhanced database management for PostgreSQL operations"""
    
    def __init__(self):
        self.db = db
    
    def get_database_info(self):
        """Get PostgreSQL database information and statistics"""
        try:
            # Get database version and basic info
            version_result = db.session.execute(text("SELECT version()")).fetchone()
            database_name = db.session.execute(text("SELECT current_database()")).fetchone()
            
            # Get table statistics
            table_stats = {}
            models = [User, Transaction, UPIValidation, ScreenshotValidation, QRValidation, FraudAlert]
            
            for model in models:
                count = model.query.count()
                table_stats[model.__tablename__] = count
            
            # Get database size
            size_result = db.session.execute(text("""
                SELECT pg_size_pretty(pg_database_size(current_database())) as size
            """)).fetchone()
            
            return {
                'version': version_result[0] if version_result else 'Unknown',
                'database_name': database_name[0] if database_name else 'Unknown',
                'size': size_result[0] if size_result else 'Unknown',
                'table_statistics': table_stats,
                'total_records': sum(table_stats.values())
            }
            
        except SQLAlchemyError as e:
            logger.error(f"Error getting database info: {str(e)}")
            return {'error': str(e)}
    
    def get_user_analytics(self, user_id=None):
        """Get comprehensive user analytics from PostgreSQL"""
        try:
            if user_id:
                # Individual user analytics
                user = User.query.get(user_id)
                if not user:
                    return {'error': 'User not found'}
                
                # Get detailed user statistics
                stats = {
                    'user_info': {
                        'id': user.id,
                        'username': user.username,
                        'email': user.email,
                        'created_at': user.created_at,
                        'is_verified': user.is_email_verified
                    },
                    'activity_stats': user.get_stats(),
                    'recent_activity': self._get_recent_user_activity(user_id)
                }
                
                return stats
            else:
                # Global analytics
                total_users = User.query.count()
                verified_users = User.query.filter_by(is_email_verified=True).count()
                
                # Recent registrations (last 7 days)
                week_ago = datetime.utcnow() - timedelta(days=7)
                recent_registrations = User.query.filter(User.created_at >= week_ago).count()
                
                # Fraud detection statistics
                total_validations = (
                    UPIValidation.query.count() + 
                    ScreenshotValidation.query.count() + 
                    QRValidation.query.count()
                )
                
                fraud_detected = (
                    UPIValidation.query.filter_by(is_suspicious=True).count() +
                    ScreenshotValidation.query.filter_by(is_fraud=True).count() +
                    QRValidation.query.filter_by(is_fraud=True).count()
                )
                
                return {
                    'user_stats': {
                        'total_users': total_users,
                        'verified_users': verified_users,
                        'verification_rate': (verified_users / total_users * 100) if total_users > 0 else 0,
                        'recent_registrations': recent_registrations
                    },
                    'fraud_stats': {
                        'total_validations': total_validations,
                        'fraud_detected': fraud_detected,
                        'fraud_rate': (fraud_detected / total_validations * 100) if total_validations > 0 else 0
                    }
                }
                
        except SQLAlchemyError as e:
            logger.error(f"Error getting user analytics: {str(e)}")
            return {'error': str(e)}
    
    def _get_recent_user_activity(self, user_id, limit=10):
        """Get recent user activity across all validation types"""
        try:
            activities = []
            
            # UPI validations
            upi_validations = UPIValidation.query.filter_by(user_id=user_id)\
                .order_by(UPIValidation.timestamp.desc()).limit(limit).all()
            for validation in upi_validations:
                activities.append({
                    'type': 'UPI Validation',
                    'timestamp': validation.timestamp,
                    'details': f"Validated {validation.upi_id}",
                    'result': 'Suspicious' if validation.is_suspicious else 'Valid'
                })
            
            # Screenshot validations
            screenshot_validations = ScreenshotValidation.query.filter_by(user_id=user_id)\
                .order_by(ScreenshotValidation.timestamp.desc()).limit(limit).all()
            for validation in screenshot_validations:
                activities.append({
                    'type': 'Screenshot Analysis',
                    'timestamp': validation.timestamp,
                    'details': f"Analyzed {validation.filename}",
                    'result': 'Fraud Detected' if validation.is_fraud else 'Legitimate'
                })
            
            # QR validations
            qr_validations = QRValidation.query.filter_by(user_id=user_id)\
                .order_by(QRValidation.timestamp.desc()).limit(limit).all()
            for validation in qr_validations:
                activities.append({
                    'type': 'QR Code Validation',
                    'timestamp': validation.timestamp,
                    'details': f"Scanned QR code from {validation.filename}",
                    'result': 'Fraud Detected' if validation.is_fraud else 'Safe'
                })
            
            # Sort by timestamp and return latest activities
            activities.sort(key=lambda x: x['timestamp'], reverse=True)
            return activities[:limit]
            
        except SQLAlchemyError as e:
            logger.error(f"Error getting recent activity: {str(e)}")
            return []
    
    def cleanup_old_data(self, days=30):
        """Clean up old verification data (older than specified days)"""
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            # Clean up old unverified users
            old_unverified = User.query.filter(
                User.is_email_verified == False,
                User.created_at < cutoff_date
            ).count()
            
            if old_unverified > 0:
                User.query.filter(
                    User.is_email_verified == False,
                    User.created_at < cutoff_date
                ).delete()
                
                logger.info(f"Cleaned up {old_unverified} old unverified users")
            
            # Clean up old verification tokens
            expired_tokens = User.query.filter(
                User.email_verification_expires < datetime.utcnow()
            ).count()
            
            if expired_tokens > 0:
                User.query.filter(
                    User.email_verification_expires < datetime.utcnow()
                ).update({
                    'email_verification_token': None,
                    'email_verification_expires': None
                })
                
                logger.info(f"Cleaned up {expired_tokens} expired verification tokens")
            
            db.session.commit()
            
            return {
                'cleaned_users': old_unverified,
                'cleaned_tokens': expired_tokens
            }
            
        except SQLAlchemyError as e:
            logger.error(f"Error during cleanup: {str(e)}")
            db.session.rollback()
            return {'error': str(e)}
    
    def create_database_indexes(self):
        """Create PostgreSQL indexes for better performance"""
        try:
            indexes = [
                # User table indexes
                "CREATE INDEX IF NOT EXISTS idx_user_email ON \"user\" (email)",
                "CREATE INDEX IF NOT EXISTS idx_user_username ON \"user\" (username)",
                "CREATE INDEX IF NOT EXISTS idx_user_created_at ON \"user\" (created_at)",
                
                # UPI validation indexes
                "CREATE INDEX IF NOT EXISTS idx_upi_validation_user_id ON upi_validation (user_id)",
                "CREATE INDEX IF NOT EXISTS idx_upi_validation_timestamp ON upi_validation (timestamp)",
                "CREATE INDEX IF NOT EXISTS idx_upi_validation_suspicious ON upi_validation (is_suspicious)",
                
                # Screenshot validation indexes
                "CREATE INDEX IF NOT EXISTS idx_screenshot_validation_user_id ON screenshot_validation (user_id)",
                "CREATE INDEX IF NOT EXISTS idx_screenshot_validation_timestamp ON screenshot_validation (timestamp)",
                "CREATE INDEX IF NOT EXISTS idx_screenshot_validation_fraud ON screenshot_validation (is_fraud)",
                
                # QR validation indexes
                "CREATE INDEX IF NOT EXISTS idx_qr_validation_user_id ON qr_validation (user_id)",
                "CREATE INDEX IF NOT EXISTS idx_qr_validation_timestamp ON qr_validation (timestamp)",
                "CREATE INDEX IF NOT EXISTS idx_qr_validation_fraud ON qr_validation (is_fraud)",
                
                # Transaction indexes
                "CREATE INDEX IF NOT EXISTS idx_transaction_user_id ON transaction (user_id)",
                "CREATE INDEX IF NOT EXISTS idx_transaction_timestamp ON transaction (timestamp)",
                "CREATE INDEX IF NOT EXISTS idx_transaction_fraud ON transaction (is_fraud)",
                
                # Fraud alert indexes
                "CREATE INDEX IF NOT EXISTS idx_fraud_alert_user_id ON fraud_alert (user_id)",
                "CREATE INDEX IF NOT EXISTS idx_fraud_alert_timestamp ON fraud_alert (timestamp)",
                "CREATE INDEX IF NOT EXISTS idx_fraud_alert_read ON fraud_alert (is_read)"
            ]
            
            created_count = 0
            for index_sql in indexes:
                try:
                    db.session.execute(text(index_sql))
                    created_count += 1
                except SQLAlchemyError as e:
                    # Index might already exist, continue
                    logger.debug(f"Index creation skipped: {str(e)}")
            
            db.session.commit()
            logger.info(f"Created or verified {created_count} database indexes")
            
            return {'indexes_created': created_count}
            
        except SQLAlchemyError as e:
            logger.error(f"Error creating indexes: {str(e)}")
            db.session.rollback()
            return {'error': str(e)}
    
    def backup_user_data(self, user_id):
        """Create a backup of user's data in JSON format"""
        try:
            user = User.query.get(user_id)
            if not user:
                return {'error': 'User not found'}
            
            # Collect all user data
            backup_data = {
                'user_info': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'phone': user.phone,
                    'created_at': user.created_at.isoformat(),
                    'is_email_verified': user.is_email_verified
                },
                'upi_validations': [],
                'screenshot_validations': [],
                'qr_validations': [],
                'fraud_alerts': []
            }
            
            # Add UPI validations
            for validation in user.upi_validations:
                backup_data['upi_validations'].append({
                    'id': validation.id,
                    'upi_id': validation.upi_id,
                    'is_valid_format': validation.is_valid_format,
                    'is_suspicious': validation.is_suspicious,
                    'timestamp': validation.timestamp.isoformat()
                })
            
            # Add screenshot validations
            for validation in user.screenshot_validations:
                backup_data['screenshot_validations'].append({
                    'id': validation.id,
                    'filename': validation.filename,
                    'is_fraud': validation.is_fraud,
                    'confidence_score': validation.confidence_score,
                    'timestamp': validation.timestamp.isoformat()
                })
            
            # Add QR validations
            for validation in user.qr_validations:
                backup_data['qr_validations'].append({
                    'id': validation.id,
                    'filename': validation.filename,
                    'qr_type': validation.qr_type,
                    'is_fraud': validation.is_fraud,
                    'fraud_score': validation.fraud_score,
                    'timestamp': validation.timestamp.isoformat()
                })
            
            return backup_data
            
        except SQLAlchemyError as e:
            logger.error(f"Error creating backup: {str(e)}")
            return {'error': str(e)}

# Global database manager instance
db_manager = DatabaseManager()