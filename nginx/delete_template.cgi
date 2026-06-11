#!/usr/bin/perl
# Delete a virtual host template.

require './nginx-lib.pl';
&ReadParse();

my $template = &clean_template_id($in{'template'});
&error("Template not found.") if (!$template || !-f &get_template_file($template));

if (!$in{'confirm'}) {
  &ui_print_header(undef, $text{'template_delete'}, "");
  print &ui_form_start("delete_template.cgi", "get");
  print &ui_hidden("template", $template), "\n";
  print &ui_hidden("confirm", "1"), "\n";
  my $xnav_confirm = &clean_xnavigation($in{'xnavigation'});
  print &ui_hidden("xnavigation", $xnav_confirm), "\n" if ($xnav_confirm);
  print &ui_table_start(&text('template_confirm_delete', &html_escape(&template_name_from_id($template))), undef, 2);
  print &ui_table_row("", $text{'template_confirm_text'});
  print &ui_table_end();
  print &ui_form_end([ [ "delete", $text{'template_delete_button'} ] ]);
  my $return = "index.cgi?mode=templates";
  $return .= "&xnavigation=" . &urlize($xnav_confirm) if ($xnav_confirm);
  &ui_print_footer($return, $text{'templates_tab'});
  exit;
}

&delete_template($template);
&webmin_log("delete", "nginx_template", $template);
$config{'messages'} = $text{'template_deleted'};
save_module_config();
my $redirect_url = "index.cgi?mode=templates";
my $xnav = &clean_xnavigation($in{'xnavigation'});
$redirect_url .= "&xnavigation=" . &urlize($xnav) if ($xnav);
&redirect($redirect_url);
