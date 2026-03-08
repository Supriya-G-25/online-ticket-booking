from django.test import TestCase, Client
from django.contrib.auth.models import User
from users.models import UserProfile


class UserProfileModelTest(TestCase):
    """Test UserProfile model"""
    
    def setUp(self):
        """Set up test user"""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_create_user_profile(self):
        """Test creating user profile"""
        profile = UserProfile.objects.create(
            user=self.user,
            phone_number='9876543210',
            address='123 Test St',
            city='TestCity',
            state='TestState',
            postal_code='12345'
        )
        self.assertEqual(profile.phone_number, '9876543210')
        self.assertEqual(profile.city, 'TestCity')
    
    def test_user_profile_string(self):
        """Test UserProfile __str__ method"""
        profile = UserProfile.objects.create(user=self.user)
        self.assertEqual(str(profile), f"{self.user.username}'s profile")


class UserRegistrationTest(TestCase):
    """Test user registration flow"""
    
    def setUp(self):
        self.client = Client()
    
    def test_register_page_loads(self):
        """Test register page loads"""
        response = self.client.get('/auth/register/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'users/register.html')
    
    def test_user_registration(self):
        """Test user can register"""
        response = self.client.post('/auth/register/', {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password1': 'securepass123',
            'password2': 'securepass123'
        }, follow=True)
        # Should create user
        self.assertTrue(User.objects.filter(username='newuser').exists())


class UserLoginTest(TestCase):
    """Test user login flow"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_login_page_loads(self):
        """Test login page loads"""
        response = self.client.get('/auth/login/')
        self.assertEqual(response.status_code, 200)
    
    def test_user_login(self):
        """Test user can login"""
        login_success = self.client.login(username='testuser', password='testpass123')
        self.assertTrue(login_success)


class UserLogoutTest(TestCase):
    """Test user logout"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
    
    def test_user_logout(self):
        """Test user can logout"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get('/auth/logout/', follow=True)
        self.assertEqual(response.status_code, 200)
