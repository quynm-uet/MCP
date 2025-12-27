package main

import (
	"encoding/json"
	"log"
	"net/http"
	"os"
	"strings"
	"time"

	"github.com/golang-jwt/jwt/v5"
)

var (
	jwtSecret     = []byte(os.Getenv("JWT_SECRET_KEY")) // shared secret (HS256/HS512)
	allowedScopes = parseAllowedScopes(os.Getenv("ALLOWED_SCOPES")) // comma-separated list of allowed scopes
)

// parseAllowedScopes parses the comma-separated list of allowed scopes
func parseAllowedScopes(scopesEnv string) []string {
	if scopesEnv == "" {
		return nil // no scope validation if empty
	}
	
	scopes := strings.Split(scopesEnv, ",")
	var trimmedScopes []string
	for _, scope := range scopes {
		trimmed := strings.TrimSpace(scope)
		if trimmed != "" {
			trimmedScopes = append(trimmedScopes, trimmed)
		}
	}
	return trimmedScopes
}

// isValidScope checks if the token scope is in the allowed scopes list
func isValidScope(tokenScope string) bool {
	// If no allowed scopes configured, skip scope validation
	if len(allowedScopes) == 0 {
		return true
	}
	
	for _, allowedScope := range allowedScopes {
		if tokenScope == allowedScope {
			return true
		}
	}
	return false
}

func validateJWT(tokenString string) (bool, error) {
	log.Printf("[JWT Validation] Starting token validation")
	
	token, err := jwt.Parse(tokenString, func(token *jwt.Token) (interface{}, error) {
		// Only allow HS256/HS512
		if _, ok := token.Method.(*jwt.SigningMethodHMAC); !ok {
			log.Printf("[JWT Validation] Invalid signing method: %v", token.Method)
			return nil, jwt.ErrTokenSignatureInvalid
		}
		log.Printf("[JWT Validation] Valid signing method: %v", token.Method)
		return jwtSecret, nil
	})
	if err != nil {
		log.Printf("[JWT Validation] Failed to parse token: %v", err)
		return false, err
	}

	if claims, ok := token.Claims.(jwt.MapClaims); ok && token.Valid {
		log.Printf("[JWT Validation] Token parsed successfully, checking claims")
		
		// Check TTL
		if exp, ok := claims["exp"].(float64); !ok || int64(exp) < time.Now().Unix() {
			if !ok {
				log.Printf("[JWT Validation] Missing 'exp' claim")
			} else {
				expTime := time.Unix(int64(exp), 0)
				log.Printf("[JWT Validation] Token expired. Expiration: %v, Current time: %v", expTime, time.Now())
			}
			return false, nil
		}
		expTime := time.Unix(int64(claims["exp"].(float64)), 0)
		log.Printf("[JWT Validation] Token TTL valid. Expires at: %v", expTime)
		
		// Check scope (only if allowed scopes are configured)
		if len(allowedScopes) > 0 {
			scope, ok := claims["scope"].(string)
			if !ok {
				log.Printf("[JWT Validation] Missing 'scope' claim in token")
				return false, nil
			}
			log.Printf("[JWT Validation] Token scope: '%s'", scope)
			if !isValidScope(scope) {
				log.Printf("[JWT Validation] Scope validation failed. Token scope '%s' not in allowed scopes: %v", scope, allowedScopes)
				return false, nil
			}
			log.Printf("[JWT Validation] Scope validation passed")
		} else {
			log.Printf("[JWT Validation] Scope validation skipped (no allowed scopes configured)")
		}
		
		log.Printf("[JWT Validation] Token is valid")
		return true, nil
	}
	log.Printf("[JWT Validation] Token validation failed - invalid claims or token")
	return false, nil
}

func authHandler(w http.ResponseWriter, r *http.Request) {
	log.Printf("[Auth Handler] Received request from %s %s", r.Method, r.RemoteAddr)
	w.Header().Set("Content-Type", "application/json")
	
	auth := r.Header.Get("Authorization")
	if !strings.HasPrefix(auth, "Bearer ") {
		log.Printf("[Auth Handler] Missing or invalid Authorization header")
		w.WriteHeader(http.StatusUnauthorized)
		json.NewEncoder(w).Encode(map[string]string{"status": "invalid", "error": "missing or invalid authorization header"})
		return
	}
	
	token := strings.TrimPrefix(auth, "Bearer ")
	log.Printf("[Auth Handler] Extracted Bearer token (length: %d)", len(token))
	
	valid, err := validateJWT(token)
	
	if valid {
		log.Printf("[Auth Handler] ✓ Token validation successful - returning 200 OK")
		w.Header().Set("x-toloka-jwt-validated", "true")
		w.WriteHeader(http.StatusOK)
	} else {
		errorMsg := "invalid token"
		if err != nil {
			errorMsg = err.Error()
		}
		log.Printf("[Auth Handler] ✗ Token validation failed: %s - returning 401 Unauthorized", errorMsg)
		w.WriteHeader(http.StatusUnauthorized)
		json.NewEncoder(w).Encode(map[string]string{"status": "invalid", "error": errorMsg})
	}
}

func healthHandler(w http.ResponseWriter, r *http.Request) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(http.StatusOK)
	json.NewEncoder(w).Encode(map[string]string{"status": "healthy"})
}

func main() {
	if len(jwtSecret) == 0 {
		log.Fatal("JWT_SECRET environment variable is required")
	}

	port := os.Getenv("PORT")
	if port == "" {
		port = "8080"
	}

	// Log configuration
	if len(allowedScopes) > 0 {
		log.Printf("Scope validation enabled. Allowed scopes: %v", allowedScopes)
	} else {
		log.Printf("Scope validation disabled (ALLOWED_SCOPES not set)")
	}

	http.HandleFunc("/validate-jwt", authHandler)
	http.HandleFunc("/health", healthHandler)
	
	log.Printf("Starting JWT validation service on port %s", port)
	log.Fatal(http.ListenAndServe(":"+port, nil))
}
