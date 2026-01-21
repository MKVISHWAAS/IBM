"""Command pattern database for duration estimation."""

from typing import Dict, Tuple
import re


class CommandPatterns:
    """Database of command patterns and their estimated durations."""
    
    # Pattern: (min_duration, max_duration) in minutes
    PATTERNS: Dict[str, Tuple[float, float]] = {
        # Install commands
        'npm install': (3.0, 5.0),
        'npm ci': (2.5, 4.0),
        'yarn install': (3.0, 5.0),
        'pip install': (2.0, 4.0),
        'poetry install': (2.5, 4.5),
        'bundle install': (2.0, 3.5),
        'maven install': (5.0, 8.0),
        'gradle build': (5.0, 8.0),
        'composer install': (2.0, 3.5),
        'apt-get install': (2.0, 3.0),
        'brew install': (2.0, 3.0),
        
        # Test commands
        'npm test': (5.0, 10.0),
        'npm run test': (5.0, 10.0),
        'yarn test': (5.0, 10.0),
        'pytest': (5.0, 10.0),
        'python -m pytest': (5.0, 10.0),
        'jest': (4.0, 8.0),
        'mvn test': (6.0, 12.0),
        'gradle test': (6.0, 12.0),
        'go test': (3.0, 6.0),
        'cargo test': (4.0, 8.0),
        'phpunit': (4.0, 8.0),
        
        # Integration/E2E tests
        'test:integration': (8.0, 15.0),
        'test:e2e': (10.0, 20.0),
        'cypress run': (10.0, 20.0),
        'playwright test': (10.0, 20.0),
        
        # Build commands
        'npm run build': (4.0, 8.0),
        'yarn build': (4.0, 8.0),
        'webpack': (4.0, 8.0),
        'vite build': (3.0, 6.0),
        'docker build': (5.0, 10.0),
        'mvn package': (6.0, 12.0),
        'gradle assemble': (5.0, 10.0),
        'go build': (2.0, 5.0),
        'cargo build': (4.0, 8.0),
        'make': (3.0, 8.0),
        'cmake': (4.0, 10.0),
        
        # Deploy commands
        'deploy': (3.0, 5.0),
        'deploy:staging': (3.0, 5.0),
        'deploy:production': (4.0, 6.0),
        'kubectl apply': (2.0, 4.0),
        'terraform apply': (3.0, 6.0),
        'aws deploy': (3.0, 5.0),
        'gcloud deploy': (3.0, 5.0),
        'heroku deploy': (2.0, 4.0),
        
        # Lint/Format commands
        'eslint': (1.0, 2.0),
        'npm run lint': (1.0, 2.0),
        'flake8': (1.0, 2.0),
        'pylint': (1.5, 2.5),
        'black': (0.5, 1.5),
        'prettier': (0.5, 1.5),
        'rubocop': (1.0, 2.0),
        'golint': (1.0, 2.0),
        
        # Database commands
        'migrate': (2.0, 4.0),
        'db:migrate': (2.0, 4.0),
        'prisma migrate': (2.0, 3.0),
        'alembic upgrade': (2.0, 3.0),
        
        # Other common commands
        'checkout': (0.5, 1.0),
        'clone': (1.0, 2.0),
        'pull': (0.5, 1.0),
        'push': (1.0, 2.0),
        'cache': (0.5, 1.0),
        'upload': (1.0, 3.0),
        'download': (1.0, 3.0),
    }
    
    @classmethod
    def estimate_duration(cls, command: str) -> float:
        """
        Estimate duration for a command.
        
        Args:
            command: The command string to estimate
            
        Returns:
            Estimated duration in minutes
        """
        command_lower = command.lower().strip()
        
        # Try exact match first
        for pattern, (min_dur, max_dur) in cls.PATTERNS.items():
            if pattern in command_lower:
                # Return average of min and max
                return (min_dur + max_dur) / 2
        
        # Check for command types by keywords
        if any(word in command_lower for word in ['install', 'add', 'get']):
            return 3.0
        elif any(word in command_lower for word in ['test', 'spec', 'check']):
            return 5.0
        elif any(word in command_lower for word in ['build', 'compile', 'bundle']):
            return 4.0
        elif any(word in command_lower for word in ['deploy', 'publish', 'release']):
            return 3.0
        elif any(word in command_lower for word in ['lint', 'format', 'style']):
            return 1.0
        
        # Default for unknown commands
        return 1.0
    
    @classmethod
    def get_command_type(cls, command: str) -> str:
        """
        Determine the type of command.
        
        Args:
            command: The command string
            
        Returns:
            Command type (install, test, build, deploy, lint, other)
        """
        command_lower = command.lower().strip()
        
        if any(word in command_lower for word in ['install', 'add', 'get', 'ci']):
            return 'install'
        elif any(word in command_lower for word in ['test', 'spec', 'check']):
            return 'test'
        elif any(word in command_lower for word in ['build', 'compile', 'bundle', 'webpack', 'make']):
            return 'build'
        elif any(word in command_lower for word in ['deploy', 'publish', 'release']):
            return 'deploy'
        elif any(word in command_lower for word in ['lint', 'format', 'style', 'prettier', 'eslint']):
            return 'lint'
        elif any(word in command_lower for word in ['migrate', 'migration', 'database', 'db']):
            return 'database'
        
        return 'other'

# Made with Bob
