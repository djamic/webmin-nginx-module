#!/usr/bin/perl
# create_server.cgi
# Create a new virtual host.

require './nginx-lib.pl';
&ReadParseMime();


my $dir = "$config{'virt_dir'}";
my $link_dir = "$config{'link_dir'}";
my $server_id = &clean_server_id($in{'newserver'});
&error("Config name is required.") if (!$server_id);
my $file = &server_file_from_id($server_id, 0);
if (-e $file) {
  &error("This file already exists.");
}

&lock_file($file);
$temp = &transname();
&copy_source_dest($file, $temp);
my $directives = $in{'directives'};
if ($in{'template'} && (!$directives || !$in{'config_dirty'})) {
  $directives = &read_template_content($in{'template'});
}
my $document_root = &default_document_root($server_id);
my $backend_url = &default_backend_url();
my %vars = &template_vars($server_id, $document_root, $backend_url);
$directives = &apply_template_vars($directives, %vars);
$directives =~ s/\r//g;
$directives =~ s/\s+$//;
@dirs = split(/\n/, $directives);
$lref = &read_file_lines($file);
if (!defined($start)) {
  $start = 0;
  $end = @$lref - 1;
}
splice(@$lref, $start, $end-$start+1, @dirs);
&flush_file_lines();

my $err = &test_config();
&error($err."config errors, probably with your newest host.") if ($err);

unlink($temp);
&unlock_file($file);
&webmin_log("create", "nginx_server", $file, \%in);

if ($link_dir) {
	# create symlink for Debian style
	&create_webfile_link($file);

	if (!-e "$link_dir/$server_id") {
		&error("Symlink couldn't be created.");
	}
}

my $redirect_url = "?mode=existing";
my $xnav = &clean_xnavigation($in{'xnavigation'});
$redirect_url .= "&xnavigation=" . &urlize($xnav) if ($xnav);
&redirect($redirect_url);
