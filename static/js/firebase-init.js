// Global Firebase Services Helper
import { initializeApp } from "https://www.gstatic.com/firebasejs/10.8.0/firebase-app.js";
import {
    getAuth,
    GoogleAuthProvider,
    signInWithPopup,
    signInWithRedirect,
    getRedirectResult
} from "https://www.gstatic.com/firebasejs/10.8.0/firebase-auth.js";
import {
    getFirestore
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

function setAuthStatus(message, isError = false) {
    const statusEl = document.getElementById('firebase-auth-status');
    if (statusEl) {
        statusEl.textContent = message;
        statusEl.className = isError
            ? 'mt-3 p-3 rounded-lg text-xs bg-rose-50 border border-rose-200 text-rose-700'
            : 'mt-3 p-3 rounded-lg text-xs bg-sky-50 border border-sky-200 text-sky-700';
        statusEl.classList.remove('hidden');
    } else if (isError) {
        alert(message);
    }
}

async function syncFirebaseUserWithBackend(user) {
    setAuthStatus('Signing you into your GiftWish dashboard...');
    const idToken = await user.getIdToken();
    const email = user.email || (user.providerData && user.providerData[0] && user.providerData[0].email) || '';

    if (!email) {
        setAuthStatus('Google account did not provide an email address.', true);
        return;
    }

    const response = await fetch('/account/firebase-auth/', {
        method: 'POST',
        credentials: 'same-origin',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken') || ''
        },
        body: JSON.stringify({
            idToken: idToken,
            email: email,
            displayName: user.displayName || '',
            photoURL: user.photoURL || ''
        })
    });

    let data = {};
    try {
        data = await response.json();
    } catch (e) {
        setAuthStatus('Server error during sign-in (status ' + response.status + '). Please try again.', true);
        return;
    }

    if (response.ok && data.status === 'ok') {
        window.location.href = data.redirect_url || '/wishlists/dashboard/';
    } else {
        setAuthStatus('Authentication failed: ' + (data.message || 'Unknown error'), true);
    }
}

// Handle redirect result if signInWithRedirect fallback was used
getRedirectResult(auth)
    .then((result) => {
        if (result && result.user) {
            return syncFirebaseUserWithBackend(result.user);
        }
    })
    .catch((error) => {
        console.error('Google Redirect Sign-In Error:', error);
        setAuthStatus('Google sign-in failed: ' + error.message, true);
    });

// 1. Google Sign-In Handler
window.loginWithGoogle = async function() {
    const provider = new GoogleAuthProvider();
    provider.setCustomParameters({ prompt: 'select_account' });
    setAuthStatus('Opening Google Sign-In...');
    try {
        const result = await signInWithPopup(auth, provider);
        await syncFirebaseUserWithBackend(result.user);
    } catch (error) {
        console.error('Google Sign-In Error:', error);
        if (error.code === 'auth/popup-blocked') {
            setAuthStatus('Popup was blocked by your browser. Redirecting to Google Sign-In...');
            await signInWithRedirect(auth, provider);
            return;
        }
        if (error.code === 'auth/popup-closed-by-user' || error.code === 'auth/cancelled-popup-request') {
            setAuthStatus('Google sign-in popup was closed before completing. Please try again.', true);
            return;
        }
        setAuthStatus('Google sign-in error: ' + (error.message || error.code || 'Unknown error'), true);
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
