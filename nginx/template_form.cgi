#!/usr/bin/perl
# Add or edit a virtual host template.

require './nginx-lib.pl';
&ReadParse();

my $template = &clean_template_id($in{'template'});
my $name = "";
my $content = &default_template_content();

if ($template) {
  $content = &read_template_content($template);
  &error("Template not found.") if (!defined($content));
  $name = &template_name_from_id($template);
}

&ui_print_header(undef, $text{'template_title'}, "");
print "<p>$text{'template_header'}</p>\n";

print &ui_form_start("save_template.cgi", "form-data");
print &ui_hidden("old_template", $template), "\n" if ($template);
my $xnav = &clean_xnavigation($in{'xnavigation'});
print &ui_hidden("xnavigation", $xnav), "\n" if ($xnav);
print &ui_table_start($text{'template_title'}, undef, 2);
print &ui_table_row($text{'template_name'},
  &ui_textbox("template_name", $name, 50));
print &ui_table_row($text{'template_content'},
  &ui_textarea("content", $content, 28, 100, undef, undef, "style='width:100%'"));
print &ui_table_end();
print &ui_form_end([ [ "save", $text{'template_save'} ] ]);

my $return = "index.cgi?mode=templates";
$return .= "&xnavigation=" . &urlize($xnav) if ($xnav);
&ui_print_footer($return, $text{'templates_tab'});
