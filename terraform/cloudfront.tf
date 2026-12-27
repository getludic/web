locals {
  domain_aliases = [var.domain_name, "www.${var.domain_name}"]
}

# ── ACM certificate (must be in us-east-1 for CloudFront) ─────────────────────

resource "aws_acm_certificate" "app" {
  provider = aws.us_east_1

  domain_name               = var.domain_name
  subject_alternative_names = ["www.${var.domain_name}"]
  validation_method         = "DNS"

  lifecycle {
    create_before_destroy = true
  }
}

# Waits until the DNS validation CNAMEs are visible. With external DNS (name.com)
# this means terraform apply will pause here until you add the records shown in
# the `acm_dns_validation_records` output.
resource "aws_acm_certificate_validation" "app" {
  provider = aws.us_east_1

  certificate_arn = aws_acm_certificate.app.arn
}

# ── Origin Access Control: lets CloudFront SigV4-sign Function URL requests ──

# Copies the viewer's original Host into X-Forwarded-Host BEFORE CloudFront
# rewrites Host to the origin's hostname for SigV4 signing. The app reads
# this back via TrustForwardedHostMiddleware so request.url_for() produces
# canonical getludic.dev URLs instead of the raw Lambda URL.
resource "aws_cloudfront_function" "forward_host" {
  name    = "${var.app_name}-forward-host"
  runtime = "cloudfront-js-2.0"
  comment = "Copy viewer Host into X-Forwarded-Host"
  publish = true
  code    = <<-EOT
    function handler(event) {
      var req = event.request;
      if (req.headers.host) {
        req.headers['x-forwarded-host'] = { value: req.headers.host.value };
      }
      return req;
    }
  EOT
}

# ── Caching ───────────────────────────────────────────────────────────────────

# Public HTML, the same for every visitor.
#
# The behavior with this policy has no origin request policy on purpose. The app
# then gets only the headers, cookies and query strings listed here, so its
# response cannot depend on anything that is missing in the cache key. When a
# page starts to use another header, add it here.
#
# Pages link to /_ludic/styles/<theme>-<hash>.css, which this policy stores too. The
# hash changes with the styles. When the app does not know the hash of an old page, it
# answers with its current styles and "no-store". The short lifetime keeps that rare
# and replaces an invalidation after each deploy.
resource "aws_cloudfront_cache_policy" "html" {
  name    = "${var.app_name}-html"
  comment = "Public HTML for a minute at most"

  # The app decides with Cache-Control what is stored and this only shortens it.
  # With min_ttl = 0, CloudFront respects "no-store", which the app sends with
  # every cookie. A response without Cache-Control is not stored.
  min_ttl     = 0
  default_ttl = 0
  max_ttl     = 60

  parameters_in_cache_key_and_forwarded_to_origin {
    enable_accept_encoding_gzip   = true
    enable_accept_encoding_brotli = true

    headers_config {
      header_behavior = "whitelist"
      headers {
        items = [
          # Set by the forward_host function. Pages and redirects contain the
          # host, and the app refuses requests without it. Do not use Host: it
          # would go to the Lambda URL, which accepts only its own.
          "X-Forwarded-Host",
          # An htmx request may get a fragment instead of a page.
          "HX-Request",
        ]
      }
    }

    cookies_config {
      cookie_behavior = "none"
    }

    query_strings_config {
      query_string_behavior = "all"
    }
  }
}

# Static files need only the host, which the app checks. Without the cookies of
# the visitor, no response made for one visitor can be stored for the others.
resource "aws_cloudfront_origin_request_policy" "static" {
  name    = "${var.app_name}-static"
  comment = "Forward only the host"

  headers_config {
    header_behavior = "whitelist"
    headers {
      items = ["X-Forwarded-Host"]
    }
  }

  cookies_config {
    cookie_behavior = "none"
  }

  query_strings_config {
    query_string_behavior = "none"
  }
}

# ── CloudFront distribution ───────────────────────────────────────────────────
#
# Note: Function URL is AuthType=NONE, so CloudFront does NOT SigV4-sign
# origin requests (no OAC). OAC for Lambda Function URLs has a known
# body-signing bug that breaks POST requests with InvalidSignatureException.
# The Function URL is publicly addressable but lives on an obscure random
# hostname; for this app (no sensitive data) that's acceptable.

resource "aws_cloudfront_distribution" "app" {
  enabled         = true
  is_ipv6_enabled = true
  http_version    = "http2and3"
  price_class     = "PriceClass_100" # NA + EU edges; cheapest, covers EU/US users
  aliases         = local.domain_aliases
  comment         = var.app_name

  origin {
    domain_name = replace(replace(aws_lambda_function_url.app.function_url, "https://", ""), "/", "")
    origin_id   = "lambda-url"

    custom_origin_config {
      http_port              = 80
      https_port             = 443
      origin_protocol_policy = "https-only"
      origin_ssl_protocols   = ["TLSv1.2"]
    }
  }

  # Pages. The routes that accept other methods have their own behavior below.
  default_cache_behavior {
    target_origin_id       = "lambda-url"
    viewer_protocol_policy = "redirect-to-https"
    allowed_methods        = ["GET", "HEAD"]
    cached_methods         = ["GET", "HEAD"]
    compress               = true
    cache_policy_id        = aws_cloudfront_cache_policy.html.id

    function_association {
      event_type   = "viewer-request"
      function_arn = aws_cloudfront_function.forward_host.arn
    }
  }

  # Never cached: the demos keep the data of the visitor in a cookie, the search
  # answers POST requests, and the status must be current.
  dynamic "ordered_cache_behavior" {
    for_each = ["/demos*", "/search*", "/status*"]

    content {
      path_pattern           = ordered_cache_behavior.value
      target_origin_id       = "lambda-url"
      viewer_protocol_policy = "redirect-to-https"
      allowed_methods        = ["GET", "HEAD", "OPTIONS", "PUT", "POST", "PATCH", "DELETE"]
      cached_methods         = ["GET", "HEAD"]
      compress               = true

      # Managed policies:
      #   CachingDisabled (4135ea2d-6df8-44a3-9df3-4b5a84be39ad)
      #   AllViewerExceptHostHeader (b689b0a8-53d0-40ab-baf2-68738e2966ac)
      #     Forwards everything to Lambda EXCEPT the Host header (Lambda needs
      #     the function URL's host for TLS; the original host arrives via
      #     X-Forwarded-Host / CloudFront-* headers).
      cache_policy_id          = "4135ea2d-6df8-44a3-9df3-4b5a84be39ad"
      origin_request_policy_id = "b689b0a8-53d0-40ab-baf2-68738e2966ac"

      function_association {
        event_type   = "viewer-request"
        function_arn = aws_cloudfront_function.forward_host.arn
      }
    }
  }

  # Cached as long as the app says, an hour now.
  ordered_cache_behavior {
    path_pattern           = "/static/*"
    target_origin_id       = "lambda-url"
    viewer_protocol_policy = "redirect-to-https"
    allowed_methods        = ["GET", "HEAD"]
    cached_methods         = ["GET", "HEAD"]
    compress               = true

    # CachingOptimized
    cache_policy_id          = "658327ea-f89d-4fab-a63d-7e88639e58f6"
    origin_request_policy_id = aws_cloudfront_origin_request_policy.static.id

    function_association {
      event_type   = "viewer-request"
      function_arn = aws_cloudfront_function.forward_host.arn
    }
  }

  viewer_certificate {
    acm_certificate_arn      = aws_acm_certificate_validation.app.certificate_arn
    ssl_support_method       = "sni-only"
    minimum_protocol_version = "TLSv1.2_2021"
  }

  restrictions {
    geo_restriction {
      restriction_type = "none"
    }
  }
}
