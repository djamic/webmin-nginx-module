#!/usr/bin/perl
# details.cgi
# Display list of nginx details

require './nginx-lib.pl';
&ReadParse();

&ui_print_header($title, "Server Details", "");

  while ( my ($key, $value) = each(%nginfo) ) {
    print &html_escape($key)." => ".&html_escape($value)."<br>";
  }

&ui_print_footer("index.cgi", "nginx index");
