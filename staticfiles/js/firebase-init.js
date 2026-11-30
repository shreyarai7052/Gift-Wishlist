// Global Firebase Services Helper
import { initializeApp } from "https://www.gstatic.com/firebasejs/10.8.0/firebase-app.js";
import { 
    getAuth, 
    GoogleAuthProvider, 
    signInWithPopup, 
    signInWithEmailAndPassword, 
    createUserWithEmailAndPassword,
    signOut,
    RecaptchaVerifier,
    signInWithPhoneNumber
} from "https://www.gstatic.com/firebasejs/10.8.0/firebase-auth.js";
import { 
    getFirestore, 
    collection, 
    doc, 
    setDoc, 
    getDoc, 
    getDocs, 
    query, 
    where, 
    addDoc, 
    onSnapshot 
} from "https://www.gstatic.com/firebasejs/10.8.0/firebase-firestore.js";

const firebaseConfig = {
    apiKey: "AIzaSyB8le5j7Z6OT5sMALK2HEhbsoY4SNPREmE",
    authDomain: "wishlistss.firebaseapp.com",
    projectId: "wishlistss",
    storageBucket: "wishlistss.firebasestorage.app",
    messagingSenderId: "763929921063",
    appId: "1:763929921063:web:1cbd05f293be8cb47ff002"
};

const app = initializeApp(firebaseConfig);
const auth = getAuth(app);
const db = getFirestore(app);

// Expose globally so templates and scripts can use them
window.firebaseApp = app;
window.firebaseAuth = auth;
window.firestoreDb = db;

// 1. Google Sign-In Handler
window.loginWithGoogle = async function() {
    const provider = new GoogleAuthProvider();
    try {
        const result = await signInWithPopup(auth, provider);
        const user = result.user;
        const idToken = await user.getIdToken();

        // Send token to Django backend to sync session
        const response = await fetch('/account/firebase-auth/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify({
                idToken: idToken,
                email: user.email,
                displayName: user.displayName,
                photoURL: user.photoURL
            })
        });

        const data = await response.json();
        if (data.status === 'ok') {
            window.location.href = data.redirect_url || '/wishlists/dashboard/';
        } else {
            alert('Authentication failed: ' + (data.message || 'Unknown error'));
        }
    } catch (error) {
        console.error('Google Sign-In Error:', error);
        // Don't show annoying alert if user simply cancelled or closed the popup window
        if (error.code !== 'auth/popup-closed-by-user' && error.code !== 'auth/cancelled-popup-request') {
            alert(error.message);
        }
    }
};

// Helper for CSRF
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}
