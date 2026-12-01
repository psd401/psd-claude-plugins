// PSD local test (not from the Printing Press generator).
// Guards the certificate check on the one HTTP client this CLI builds.

package client

import (
	"net/http"
	"net/http/httptest"
	"net/url"
	"strings"
	"testing"
	"time"
)

// surf skips TLS certificate verification unless the builder calls
// SecureTLS(). This CLI sends the user's session to the service, so its
// client must refuse a server whose certificate no trust store vouches for.
// httptest.NewTLSServer serves exactly such a certificate.
func TestHTTPClientRejectsUntrustedCertificate(t *testing.T) {
	srv := httptest.NewTLSServer(http.HandlerFunc(func(w http.ResponseWriter, _ *http.Request) {
		w.WriteHeader(http.StatusOK)
	}))
	defer srv.Close()

	for _, tc := range []struct {
		name string
		jar  http.CookieJar
	}{
		{name: "surf session jar", jar: nil},
		{name: "caller-supplied jar", jar: noopJar{}},
	} {
		t.Run(tc.name, func(t *testing.T) {
			resp, err := newHTTPClient(5*time.Second, tc.jar).Get(srv.URL)
			if err == nil {
				resp.Body.Close()
				t.Fatalf("request to a server with an untrusted certificate succeeded (HTTP %d); certificate verification is off", resp.StatusCode)
			}
			if !strings.Contains(err.Error(), "certificate") {
				t.Fatalf("request failed, but not on the certificate: %v", err)
			}
		})
	}
}

type noopJar struct{}

func (noopJar) SetCookies(*url.URL, []*http.Cookie) {}
func (noopJar) Cookies(*url.URL) []*http.Cookie     { return nil }
