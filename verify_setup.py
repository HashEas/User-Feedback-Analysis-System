"""
Setup verification script
Checks if all required files and dependencies are in place
"""
import sys
from pathlib import Path
import os

def check_files():
    """Check if required files exist"""
    print("Checking required files...")
    
    required_files = [
        "data/app_store_reviews.csv",
        "data/support_emails.csv",
        "data/expected_classifications.csv",
        "config.py",
        "processing_pipeline.py",
        "streamlit_app.py",
        "main.py",
        "requirements.txt"
    ]
    
    missing_files = []
    for file_path in required_files:
        if not Path(file_path).exists():
            missing_files.append(file_path)
            print(f"  ❌ Missing: {file_path}")
        else:
            print(f"  ✅ Found: {file_path}")
    
    return len(missing_files) == 0


def check_directories():
    """Check if required directories exist or can be created"""
    print("\nChecking directories...")
    
    directories = [
        "data",
        "output",
        "logs",
        "agents",
        "utils"
    ]
    
    all_ok = True
    for dir_path in directories:
        path = Path(dir_path)
        if path.exists():
            print(f"  ✅ Directory exists: {dir_path}")
        else:
            try:
                path.mkdir(parents=True, exist_ok=True)
                print(f"  ✅ Created directory: {dir_path}")
            except Exception as e:
                print(f"  ❌ Cannot create directory {dir_path}: {e}")
                all_ok = False
    
    return all_ok


def check_dependencies():
    """Check if required Python packages are installed"""
    print("\nChecking dependencies...")
    
    required_packages = [
        "crewai",
        "streamlit",
        "pandas",
        "langchain",
        "langchain_openai",
        "openai"
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace("-", "_"))
            print(f"  ✅ Installed: {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"  ❌ Missing: {package}")
    
    if missing_packages:
        print(f"\n⚠️  Install missing packages with: pip install {' '.join(missing_packages)}")
        return False
    
    return True


def check_env_file():
    """Check if .env file exists"""
    print("\nChecking environment configuration...")
    
    env_file = Path(".env")
    if env_file.exists():
        print("  ✅ .env file exists")
        
        # Check if OPENAI_API_KEY is set
        from dotenv import load_dotenv
        load_dotenv()
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            print("  ✅ OPENAI_API_KEY is set")
            return True
        else:
            print("  ⚠️  OPENAI_API_KEY not found in .env file")
            print("     Please add: OPENAI_API_KEY=your_key_here")
            return False
    else:
        print("  ⚠️  .env file not found")
        print("     Please create .env file with: OPENAI_API_KEY=your_key_here")
        return False


def main():
    """Run all checks"""
    print("=" * 60)
    print("User Feedback Analysis System - Setup Verification")
    print("=" * 60)
    
    checks = [
        ("Files", check_files),
        ("Directories", check_directories),
        ("Dependencies", check_dependencies),
        ("Environment", check_env_file)
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ Error checking {name}: {e}")
            results.append((name, False))
    
    print("\n" + "=" * 60)
    print("Summary:")
    print("=" * 60)
    
    all_passed = True
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status}: {name}")
        if not result:
            all_passed = False
    
    print("=" * 60)
    
    if all_passed:
        print("\n✅ All checks passed! System is ready to use.")
        print("\nNext steps:")
        print("  1. Run: streamlit run streamlit_app.py")
        print("  2. Or run: python main.py")
        return 0
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())