#!/usr/bin/perl
# Save a virtual host template.

require './nginx-lib.pl';
&ReadParseMime();

my $old_template = &clean_template_id($in{'old_template'});
my $new_template = &template_id_from_name($in{'template_name'});
&error("Template name is required.") if (!$new_template);

my $new_file = &get_template_file($new_template);
if ((!$old_template || $old_template ne $new_template) && -e $new_file) {
  &error("A template with this name already exists.");
}

&write_template_content($new_template, $in{'content'});

if ($old_template && $old_template ne $new_template) {
  my $old_file = &get_template_file($old_template);
  if ($old_file && -f $old_file) {
    &lock_file($old_file);
    unlink($old_file);
    &unlock_file($old_file);
  }
}

&webmin_log("save", "nginx_template", $new_template, \%in);
$config{'messages'} = $text{'template_saved'};
save_module_config();
my $redirect_url = "index.cgi?mode=templates";
my $xnav = &clean_xnavigation($in{'xnavigation'});
$redirect_url .= "&xnavigation=" . &urlize($xnav) if ($xnav);
&redirect($redirect_url);
