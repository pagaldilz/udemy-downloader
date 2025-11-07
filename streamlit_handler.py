# -*- coding: utf-8 -*-
"""
Streamlit log handler for real-time log display in Streamlit applications.
"""
import logging
from collections import deque


class StreamlitLogHandler(logging.Handler):
    """
    Custom logging handler that writes log messages to Streamlit session state.
    This allows real-time log display in Streamlit applications.
    """
    
    def __init__(self, session_state_key='logs', max_logs=1000):
        """
        Initialize the Streamlit log handler.
        
        Args:
            session_state_key: Key in st.session_state to store logs
            max_logs: Maximum number of log entries to keep (to prevent memory issues)
        """
        super().__init__()
        self.session_state_key = session_state_key
        self.max_logs = max_logs
    
    def emit(self, record):
        """
        Emit a log record to Streamlit session state.
        
        Args:
            record: LogRecord instance
        """
        try:
            import streamlit as st
            
            # Format the log message
            msg = self.format(record)
            
            # Initialize logs list in session state if it doesn't exist
            if self.session_state_key not in st.session_state:
                st.session_state[self.session_state_key] = deque(maxlen=self.max_logs)
            
            # Add log entry with metadata
            log_entry = {
                'level': record.levelname,
                'message': msg,
                'timestamp': record.created,
                'module': record.module,
                'funcName': record.funcName,
                'lineno': record.lineno
            }
            
            # Append to deque (automatically handles max size)
            st.session_state[self.session_state_key].append(log_entry)
            
        except ImportError:
            # Streamlit not available, skip
            pass
        except Exception:
            # Don't let logging errors break the application
            self.handleError(record)
    
    def get_logs(self):
        """
        Get all logs from session state.
        
        Returns:
            list: List of log entries
        """
        try:
            import streamlit as st
            if self.session_state_key in st.session_state:
                return list(st.session_state[self.session_state_key])
            return []
        except ImportError:
            return []
    
    def clear_logs(self):
        """
        Clear all logs from session state.
        """
        try:
            import streamlit as st
            if self.session_state_key in st.session_state:
                st.session_state[self.session_state_key] = deque(maxlen=self.max_logs)
        except ImportError:
            pass

